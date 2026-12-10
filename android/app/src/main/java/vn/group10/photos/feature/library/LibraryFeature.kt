package vn.group10.photos.feature.library

import android.content.ContentResolver
import okhttp3.HttpUrl
import okhttp3.OkHttpClient
import vn.group10.photos.feature.library.data.ApiLibraryRepository
import vn.group10.photos.feature.library.data.ContentUriUploadSource
import vn.group10.photos.feature.library.data.FakeLibraryRepository
import vn.group10.photos.feature.library.data.LibraryRepository
import vn.group10.photos.feature.library.ui.LibraryViewModel
import vn.group10.photos.feature.library.ui.PhotoDetailViewModel
import vn.group10.photos.feature.library.ui.UploadViewModel

/**
 * Tạo repository và ViewModel thư viện trong phạm vi một phiên đăng nhập.
 * MainActivity cung cấp OkHttpClient dùng chung và baseUrl kết thúc bằng /v1/.
 */
class LibraryFeature private constructor(val repository: LibraryRepository, val usingFake: Boolean) {
    companion object {
        const val ROUTE_LIBRARY = "library"
        const val ROUTE_UPLOAD = "library/upload"
        const val ROUTE_PHOTO = "library/photo/{photoId}"

        fun live(client: OkHttpClient, baseUrl: HttpUrl) = LibraryFeature(ApiLibraryRepository(client, baseUrl), false)

        /** Chỉ cho bản debug/dev UI; màn hình hiện nhãn dữ liệu giả. */
        fun fakeForDevelopment() = LibraryFeature(FakeLibraryRepository(), true)
    }

    fun libraryViewModel() = LibraryViewModel(repository, usingFake)

    fun uploadViewModel(resolver: ContentResolver) = UploadViewModel(repository, ContentUriUploadSource(resolver))

    fun photoDetailViewModel(photoId: String) = PhotoDetailViewModel(repository, photoId)
}
