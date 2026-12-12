package vn.group10.photos.feature.library

import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.MainDispatcherRule
import vn.group10.photos.feature.library.data.FakeLibraryRepository
import vn.group10.photos.feature.library.data.LibraryRepository
import vn.group10.photos.feature.library.data.UploadSource
import vn.group10.photos.feature.library.model.ApiError
import vn.group10.photos.feature.library.model.LibraryResult
import vn.group10.photos.feature.library.model.Photo
import vn.group10.photos.feature.library.model.PhotoPage
import vn.group10.photos.feature.library.model.ProcessingStatus
import vn.group10.photos.feature.library.model.Quota
import vn.group10.photos.feature.library.model.SignedUrl
import vn.group10.photos.feature.library.ui.LibraryViewModel
import vn.group10.photos.feature.library.ui.PhotoDetailViewModel
import vn.group10.photos.feature.library.ui.UploadViewModel

class LibraryViewModelsTest {
    @get:Rule val main = MainDispatcherRule()

    private fun photo(id: String) = Photo(id, "$id.jpg", 1, ProcessingStatus.PENDING,
        ProcessingStatus.PENDING, ProcessingStatus.PENDING, "2026-12-08T00:00:00+07:00", null, null, false)

    private class Repository(val photos: List<Photo>) : LibraryRepository by FakeLibraryRepository() {
        val reads = mutableListOf<String>()
        var quotaCalls = 0
        var urlCalls = 0
        var failRead = false
        override suspend fun listPhotos(cursor: String?, limit: Int, collection: String): LibraryResult<PhotoPage> =
            LibraryResult.Ok(PhotoPage(if (cursor == null) photos else emptyList(), if (cursor == null) "next" else null))
        override suspend fun getPhoto(photoId: String): LibraryResult<Photo> {
            reads += photoId
            return if (failRead) LibraryResult.Failure(ApiError("NETWORK_ERROR", "Offline", true), null)
                else LibraryResult.Ok(photos.first { it.photoId == photoId })
        }
        override suspend fun quota(): LibraryResult<Quota> {
            quotaCalls++
            return LibraryResult.Ok(Quota(0, 0, 100, 100))
        }
        override suspend fun photoUrl(photoId: String, variant: String): LibraryResult<SignedUrl> {
            urlCalls++
            error("ViewModel must leave signed URLs to SignedPhoto")
        }
    }

    @Test
    fun `pending refresh is bounded and rotates through all photos`() = runTest {
        val repository = Repository((0 until 100).map { photo("p$it") })
        val vm = LibraryViewModel(repository, false)
        vm.refresh()
        repeat(10) {
            val before = repository.reads.size
            vm.refreshPending()
            assertEquals(10, repository.reads.size - before)
        }
        assertEquals(100, repository.reads.toSet().size)
    }

    @Test
    fun `failed analysis step does not stop remaining pending steps`() = runTest {
        val mixed = photo("p").copy(ocrStatus = ProcessingStatus.FAILED)
        val repository = Repository(listOf(mixed))
        val vm = LibraryViewModel(repository, false)
        vm.refresh()
        vm.refreshPending()
        assertEquals(listOf("p"), repository.reads)
    }

    @Test
    fun `load more does not reload quota`() = runTest {
        val repository = Repository(listOf(photo("p")))
        val vm = LibraryViewModel(repository, false)
        vm.refresh()
        vm.loadMore()
        assertEquals(1, repository.quotaCalls)
        assertFalse(vm.state.value.loading)
    }

    @Test
    fun `detail fetches metadata only and keeps photo on refresh failure`() = runTest {
        val repository = Repository(listOf(photo("p")))
        val vm = PhotoDetailViewModel(repository, "p")
        vm.load()
        assertNotNull(vm.state.value.photo)
        assertEquals(0, repository.urlCalls)
        repository.failRead = true
        vm.refreshPending()
        assertNotNull(vm.state.value.photo)
        assertNull(vm.state.value.error)
        assertEquals("NETWORK_ERROR", vm.state.value.refreshError!!.code)
        repository.failRead = false
        vm.refreshPending()
        assertNull(vm.state.value.refreshError)
    }

    @Test
    fun `all unreadable selections show notice without starting upload`() = runTest {
        val vm = UploadViewModel(FakeLibraryRepository(), UploadSource { error("Must not open") })
        vm.upload(emptyList(), skippedCount = 3)
        assertTrue(vm.selectionNotice.value!!.contains("3"))
        assertNull(vm.state.value.session)
        assertFalse(vm.state.value.running)
    }
}
