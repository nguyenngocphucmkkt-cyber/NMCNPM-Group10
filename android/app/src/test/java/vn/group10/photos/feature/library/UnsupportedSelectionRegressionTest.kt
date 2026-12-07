package vn.group10.photos.feature.library

import java.io.ByteArrayInputStream
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Test
import vn.group10.photos.feature.library.data.FakeLibraryRepository
import vn.group10.photos.feature.library.data.UploadSource
import vn.group10.photos.feature.library.domain.UploadCoordinator
import vn.group10.photos.feature.library.model.UploadItemStatus
import vn.group10.photos.feature.library.model.UploadSession

/**
 * Hồi quy (review 04/12): Backend từ chối CẢ LÔ khi có tên không phải .jpg/.jpeg/.png hoặc quá 100 mục.
 * Ảnh HEIC/WebP từ Photo Picker không được làm hỏng các ảnh JPEG/PNG cùng lô. Fake mô phỏng đúng 422 này.
 */
class UnsupportedSelectionRegressionTest {
    private val source = UploadSource { ByteArrayInputStream(ByteArray(100)) }

    private fun entry(id: Int, name: String) =
        UploadSession.Entry("00000000-0000-4000-8000-%012d".format(id), "uri:$id", name, 100)

    @Test
    fun `unsupported file stays local and supported files still upload`() = runTest {
        val repository = FakeLibraryRepository()
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(UploadSession("10000000-0000-4000-8000-000000000000", listOf(entry(1, "a.jpg"), entry(2, "b.HEIC"))))

        val rows = coordinator.state.value.rows.associateBy { it.name }
        assertEquals(UploadItemStatus.STORED, rows.getValue("a.jpg").status)
        assertEquals(UploadItemStatus.FAILED, rows.getValue("b.HEIC").status)
        assertEquals("UNSUPPORTED_MEDIA_TYPE", rows.getValue("b.HEIC").error!!.code)
        assertNull(coordinator.state.value.batchError)
        assertEquals(1, repository.putCalls)
        assertEquals(1, repository.photoCount)
        assertFalse(coordinator.state.value.canRetry)
    }

    @Test
    fun `retry after lost reserve keeps unsupported row local`() = runTest {
        val repository = FakeLibraryRepository().apply { dropNextReserve = true }
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(UploadSession("20000000-0000-4000-8000-000000000000", listOf(entry(3, "c.png"), entry(4, "d.webp"))))
        assertEquals(2, coordinator.state.value.rows.size)

        coordinator.retryFailed()
        val rows = coordinator.state.value.rows.associateBy { it.name }
        assertEquals(2, rows.size)
        assertEquals(UploadItemStatus.STORED, rows.getValue("c.png").status)
        assertEquals("UNSUPPORTED_MEDIA_TYPE", rows.getValue("d.webp").error!!.code)
        assertEquals(1, repository.reserveCalls)
        assertEquals(1, repository.putCalls)
    }

    @Test
    fun `more than one hundred items is rejected before reserve`() = runTest {
        val repository = FakeLibraryRepository()
        val coordinator = UploadCoordinator(repository, source)
        coordinator.start(UploadSession("30000000-0000-4000-8000-000000000000", (1..101).map { entry(100 + it, "p$it.jpg") }))

        assertEquals("INVALID_UPLOAD", coordinator.state.value.batchError!!.code)
        assertEquals(0, repository.reserveCalls)
        assertEquals(0, repository.putCalls)
        assertFalse(coordinator.state.value.running)
    }
}
