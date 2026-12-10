package vn.group10.photos.feature.library

import java.io.ByteArrayInputStream
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import vn.group10.photos.feature.library.data.FakeLibraryRepository
import vn.group10.photos.feature.library.data.LibraryRepository
import vn.group10.photos.feature.library.data.UploadSource
import vn.group10.photos.feature.library.domain.UploadCoordinator
import vn.group10.photos.feature.library.model.ApiError
import vn.group10.photos.feature.library.model.LibraryResult
import vn.group10.photos.feature.library.model.SelectedFile
import vn.group10.photos.feature.library.model.UploadItem
import vn.group10.photos.feature.library.model.UploadItemStatus
import vn.group10.photos.feature.library.model.UploadPlanner
import vn.group10.photos.feature.library.model.UploadRow
import vn.group10.photos.feature.library.model.UploadSession

/**
 * Kiểm retry khi client báo lỗi mạng nhưng mục trên server vẫn PENDING.
 * Dùng FakeLibraryRepository (FAKE) mô phỏng mất mạng trước/sau khi request tới server.
 */
class UploadRetryRegressionTest {
    private val files = mapOf("uri:a" to ByteArray(100), "uri:b" to ByteArray(200))
    private val source = UploadSource { key -> ByteArrayInputStream(files.getValue(key)) }
    private var counter = 0

    private fun session(vararg names: Pair<String, String>): UploadSession =
        UploadSession.create(names.map { (key, name) -> SelectedFile(key, name, files.getValue(key).size.toLong()) }) {
            "00000000-0000-4000-8000-%012d".format(counter++)
        }

    private fun twoFiles() = session("uri:a" to "a.jpg", "uri:b" to "b.png")

    @Test
    fun `put lost before reaching server is resent on retry`() = runTest {
        val repository = FakeLibraryRepository(limitBytes = 1_000).apply { dropUploadOf.add("b.png") }
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(twoFiles())
        assertEquals("NETWORK_ERROR", coordinator.state.value.rows[1].error!!.code)
        assertTrue(coordinator.state.value.canRetry)
        coordinator.retryFailed()
        val state = coordinator.state.value
        assertEquals(listOf(UploadItemStatus.STORED, UploadItemStatus.STORED), state.rows.map { it.status })
        assertEquals(2, repository.photoCount)
        assertEquals(300L, state.quota!!.usedBytes)
        assertEquals(0L, state.quota!!.reservedBytes)
        assertFalse(state.canRetry)
    }

    @Test
    fun `reserve response lost keeps session and retry uploads everything once`() = runTest {
        val repository = FakeLibraryRepository(limitBytes = 1_000).apply { loseNextReserveResponse = true }
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(twoFiles())
        val first = coordinator.state.value
        assertEquals("NETWORK_ERROR", first.batchError!!.code)
        assertEquals(2, first.rows.size)
        assertTrue(first.canRetry)
        assertEquals(300L, first.quota!!.reservedBytes) // Server đã giữ chỗ dù app không nhận được phản hồi.
        coordinator.retryFailed()
        val state = coordinator.state.value
        assertEquals(listOf(UploadItemStatus.STORED, UploadItemStatus.STORED), state.rows.map { it.status })
        assertEquals(2, repository.photoCount)
        assertEquals(300L, state.quota!!.usedBytes)
        assertEquals(0L, state.quota!!.reservedBytes) // Không giữ chỗ lần hai.
    }

    @Test
    fun `reserve dropped before server then retry reserves and uploads`() = runTest {
        val repository = FakeLibraryRepository(limitBytes = 1_000).apply { dropNextReserve = true }
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(twoFiles())
        assertEquals(0, repository.putCalls)
        assertTrue(coordinator.state.value.canRetry)
        coordinator.retryFailed()
        assertEquals(2, repository.photoCount)
        assertEquals(300L, coordinator.state.value.quota!!.usedBytes)
    }

    @Test
    fun `stored on server but response lost is not uploaded again`() = runTest {
        val repository = FakeLibraryRepository(limitBytes = 1_000).apply { loseUploadResponseOf.add("a.jpg") }
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(twoFiles())
        assertEquals(UploadItemStatus.FAILED, coordinator.state.value.rows[0].status)
        val putsBefore = repository.putCalls
        coordinator.retryFailed()
        val state = coordinator.state.value
        assertEquals(putsBefore, repository.putCalls) // Đối chiếu thấy STORED: không gửi lại byte.
        assertEquals(UploadItemStatus.STORED, state.rows[0].status)
        assertNotNull(state.rows[0].photoId)
        assertEquals(2, repository.photoCount)
        assertEquals(300L, state.quota!!.usedBytes)
    }

    @Test
    fun `item held by another live transfer is not contested`() = runTest {
        val repository = FakeLibraryRepository(limitBytes = 1_000).apply { dropUploadOf.add("b.png") }
        val coordinator = UploadCoordinator(repository, source)
        val created = twoFiles()
        coordinator.start(created)
        repository.markUploading(created.entries[1].itemId)
        val putsBefore = repository.putCalls
        coordinator.retryFailed()
        assertEquals(putsBefore, repository.putCalls)
        assertEquals(UploadItemStatus.UPLOADING, coordinator.state.value.rows[1].status)
        assertTrue(coordinator.state.value.canRetry) // Vẫn cho thử lại sau khi lượt kia kết thúc.
    }

    @Test
    fun `same request and item ids are reused across retries`() = runTest {
        val repository = FakeLibraryRepository(limitBytes = 1_000).apply { dropUploadOf.add("a.jpg") }
        val coordinator = UploadCoordinator(repository, source)
        val created = twoFiles()
        coordinator.start(created)
        coordinator.retryFailed()
        assertEquals(created, coordinator.state.value.session)
        assertEquals(created.entries.map { it.itemId }, coordinator.state.value.rows.map { it.itemId })
    }

    @Test
    fun `retry of another item does not resend a missing source`() = runTest {
        val fake = FakeLibraryRepository(limitBytes = 1_000).apply { dropUploadOf.add("b.png") }
        var unavailableCalls = 0
        val repository = object : LibraryRepository by fake {
            override suspend fun uploadItem(session: UploadSession, entry: UploadSession.Entry, contentType: String, source: UploadSource): LibraryResult<UploadItem> {
                if (entry.name == "a.jpg") {
                    unavailableCalls++
                    return LibraryResult.Failure(ApiError("SOURCE_UNAVAILABLE", "Choose again", false), null)
                }
                return fake.uploadItem(session, entry, contentType, source)
            }
        }
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(twoFiles())
        assertTrue(coordinator.state.value.canRetry)
        coordinator.retryFailed()
        val state = coordinator.state.value
        assertEquals(1, unavailableCalls)
        assertEquals(2, state.rows.size)
        assertEquals("SOURCE_UNAVAILABLE", state.rows[0].error!!.code)
        assertEquals(UploadItemStatus.STORED, state.rows[1].status)
        assertFalse(state.canRetry)
    }

    @Test
    fun `quota refusal during retry can recover after storage is freed`() = runTest {
        val fake = FakeLibraryRepository(limitBytes = 1_000, failNextUploadOf = mutableSetOf("b.png"))
        var quotaBlocked = false
        val sentNames = mutableListOf<String>()
        val repository = object : LibraryRepository by fake {
            override suspend fun uploadItem(session: UploadSession, entry: UploadSession.Entry, contentType: String, source: UploadSource): LibraryResult<UploadItem> {
                sentNames += entry.name
                if (entry.name == "b.png" && quotaBlocked) {
                    return LibraryResult.Failure(ApiError("QUOTA_EXCEEDED", "Storage full", false), 507)
                }
                return fake.uploadItem(session, entry, contentType, source)
            }
        }
        val coordinator = UploadCoordinator(repository, source)
        val created = twoFiles()
        coordinator.start(created)
        val storedId = coordinator.state.value.rows[0].photoId
        quotaBlocked = true
        coordinator.retryFailed()
        val blocked = coordinator.state.value
        assertEquals("QUOTA_EXCEEDED", blocked.rows[1].error!!.code)
        assertTrue(blocked.canRetry)
        assertFalse(created.entries[1].itemId in blocked.rejected)
        assertTrue(blocked.localRows.isEmpty())
        quotaBlocked = false
        coordinator.retryFailed()
        val recovered = coordinator.state.value
        assertEquals(listOf(UploadItemStatus.STORED, UploadItemStatus.STORED), recovered.rows.map { it.status })
        assertEquals(storedId, recovered.rows[0].photoId)
        assertEquals(created, recovered.session)
        assertEquals(1, sentNames.count { it == "a.jpg" })
        assertEquals(3, sentNames.count { it == "b.png" })
        assertEquals(300L, recovered.quota!!.usedBytes)
        assertFalse(recovered.canRetry)
    }

    @Test
    fun `item conflict can be reconciled on the next manual retry`() = runTest {
        val fake = FakeLibraryRepository(limitBytes = 1_000)
        var conflictNext = true
        val repository = object : LibraryRepository by fake {
            override suspend fun uploadItem(session: UploadSession, entry: UploadSession.Entry, contentType: String, source: UploadSource): LibraryResult<UploadItem> {
                if (entry.name == "b.png" && conflictNext) {
                    conflictNext = false
                    return LibraryResult.Failure(ApiError("UPLOAD_ITEM_CONFLICT", "Another transfer", false), 409)
                }
                return fake.uploadItem(session, entry, contentType, source)
            }
        }
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(twoFiles())
        assertTrue(coordinator.state.value.canRetry)
        assertTrue(coordinator.state.value.rejected.isEmpty())
        coordinator.retryFailed()
        assertEquals(listOf(UploadItemStatus.STORED, UploadItemStatus.STORED), coordinator.state.value.rows.map { it.status })
        assertEquals(2, fake.photoCount)
    }

    @Test
    fun `server error flag does not permanently block manual reconciliation`() {
        for (code in listOf("QUOTA_EXCEEDED", "UPLOAD_ITEM_CONFLICT")) {
            val row = UploadRow("i", "a.jpg", 1, UploadItemStatus.FAILED, error = ApiError(code, "Resolve condition", false))
            assertTrue(row.canRetry)
            assertEquals(listOf(row), UploadPlanner.itemsToSend(listOf(row)))
        }
        for (code in listOf("SOURCE_UNAVAILABLE", "SESSION_CHANGED", "UNSUPPORTED_MEDIA_TYPE")) {
            val row = UploadRow("i", "a.jpg", 1, UploadItemStatus.FAILED, error = ApiError(code, "Choose again", false))
            assertFalse(row.canRetry)
            assertTrue(UploadPlanner.itemsToSend(listOf(row)).isEmpty())
        }
    }
}
