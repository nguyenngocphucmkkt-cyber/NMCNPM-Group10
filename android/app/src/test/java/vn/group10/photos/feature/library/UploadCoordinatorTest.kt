package vn.group10.photos.feature.library

import java.io.ByteArrayInputStream
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import vn.group10.photos.feature.library.data.FakeLibraryRepository
import vn.group10.photos.feature.library.data.UploadSource
import vn.group10.photos.feature.library.domain.UploadCoordinator
import vn.group10.photos.feature.library.model.AnalysisState
import vn.group10.photos.feature.library.model.Photo
import vn.group10.photos.feature.library.model.ProcessingStatus
import vn.group10.photos.feature.library.model.SelectedFile
import vn.group10.photos.feature.library.model.UploadItemStatus
import vn.group10.photos.feature.library.model.UploadPlanner
import vn.group10.photos.feature.library.model.UploadRow
import vn.group10.photos.feature.library.model.UploadSession
import vn.group10.photos.feature.library.model.formatBytes

/** Test thuần JVM với FakeLibraryRepository (FAKE, không gọi API thật). */
class UploadCoordinatorTest {
    private val files = mapOf("uri:a" to ByteArray(100), "uri:b" to ByteArray(200))
    private val source = UploadSource { key -> ByteArrayInputStream(files.getValue(key)) }

    private var counter = 0

    /** Mỗi lượt chọn ảnh có requestId/itemId mới, cố định trong lượt đó. */
    private fun session(vararg names: Pair<String, String>): UploadSession =
        UploadSession.create(names.map { (key, name) -> SelectedFile(key, name, files.getValue(key).size.toLong()) }) {
            "00000000-0000-4000-8000-%012d".format(counter++)
        }

    @Test
    fun `ids are created once and kept for retry`() {
        val created = session("uri:a" to "a.jpg", "uri:b" to "b.png")
        assertEquals(2, created.entries.map { it.itemId }.toSet().size)
        assertFalse(created.entries.any { it.itemId == created.requestId })
    }

    @Test
    fun `uploads all items and counts quota once`() = runTest {
        val repository = FakeLibraryRepository(limitBytes = 1_000)
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(session("uri:a" to "a.jpg", "uri:b" to "b.png"))
        val state = coordinator.state.value
        assertEquals(listOf(UploadItemStatus.STORED, UploadItemStatus.STORED), state.rows.map { it.status })
        assertEquals(300L, state.quota!!.usedBytes)
        assertEquals("Đã lưu 2 ảnh", state.summary)
    }

    @Test
    fun `retry sends only failed item and keeps stored photo id`() = runTest {
        val repository = FakeLibraryRepository(limitBytes = 1_000, failNextUploadOf = mutableSetOf("b.png"))
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(session("uri:a" to "a.jpg", "uri:b" to "b.png"))
        val first = coordinator.state.value
        assertEquals(UploadItemStatus.FAILED, first.rows[1].status)
        assertTrue(first.rows[1].error!!.retryable)
        val storedId = first.rows[0].photoId
        val callsBefore = repository.putCalls
        coordinator.retryFailed()
        val after = coordinator.state.value
        assertEquals(callsBefore + 1, repository.putCalls)
        assertEquals(storedId, after.rows[0].photoId)
        assertEquals(UploadItemStatus.STORED, after.rows[1].status)
        assertEquals(300L, after.quota!!.usedBytes)
    }

    @Test
    fun `quota exceeded is shown as batch error`() = runTest {
        val coordinator = UploadCoordinator(FakeLibraryRepository(limitBytes = 150), source)
        coordinator.start(session("uri:a" to "a.jpg", "uri:b" to "b.png"))
        assertEquals("QUOTA_EXCEEDED", coordinator.state.value.batchError!!.code)
        assertFalse(coordinator.state.value.running)
    }

    @Test
    fun `duplicate names are kept with suffix`() = runTest {
        val repository = FakeLibraryRepository()
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(session("uri:a" to "bien.jpg"))
        coordinator.start(session("uri:b" to "bien.jpg"))
        assertEquals("bien (1).jpg", coordinator.state.value.rows.single().name)
    }

    @Test
    fun `unsupported extension fails locally without upload`() = runTest {
        val repository = FakeLibraryRepository()
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(session("uri:a" to "a.gif"))
        assertEquals("UNSUPPORTED_MEDIA_TYPE", coordinator.state.value.rows.single().error!!.code)
        assertEquals(0, repository.putCalls)
    }

    @Test
    fun `planner never resends stored or uploading items`() {
        val rows = listOf(
            UploadRow("1", "a", 1, UploadItemStatus.STORED, "p"),
            UploadRow("2", "b", 1, UploadItemStatus.FAILED),
            UploadRow("3", "c", 1, UploadItemStatus.PENDING),
            UploadRow("4", "d", 1, UploadItemStatus.UPLOADING),
        )
        assertEquals(listOf("2", "3"), UploadPlanner.itemsToSend(rows).map { it.itemId })
        assertEquals(listOf("3"), UploadPlanner.itemsToSend(rows, excluded = setOf("2")).map { it.itemId })
    }

    @Test
    fun `saved is distinct from searchable`() {
        fun photo(vararg s: ProcessingStatus) =
            Photo("p", "a.jpg", 1, s[0], s[1], s[2], "2026-12-04T00:00:00+07:00", null, null, false)
        val p = ProcessingStatus.PENDING
        val ok = ProcessingStatus.SUCCEEDED
        assertEquals(AnalysisState.ANALYZING, photo(ok, p, p).analysis)
        assertEquals(AnalysisState.SEARCHABLE, photo(ok, ok, ok).analysis)
        assertEquals(AnalysisState.ANALYSIS_FAILED, photo(ok, ok, ProcessingStatus.FAILED).analysis)
    }

    @Test
    fun `bytes are formatted in binary units`() {
        assertEquals("512 B", formatBytes(512))
        assertEquals("1.5 KB", formatBytes(1536))
    }
}
