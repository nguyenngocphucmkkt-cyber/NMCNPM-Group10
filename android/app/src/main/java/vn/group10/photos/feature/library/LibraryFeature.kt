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
 * Điểm ráp của feature thư viện cho core/navigation (Huy). Feature không sửa Gradle/core.
 *
 * Huy cần: (1) OkHttpClient đã gắn access token + header ngrok, (2) baseUrl .../v1/ từ local.properties,
 * (3) đăng ký 3 route: "library", "library/upload", "library/photo/{photoId}" gọi các composable
 * LibraryScreen, UploadScreen, PhotoDetailScreen với ViewModel tạo bằng các hàm dưới đây.
 * Dependency cần có trong app/build.gradle.kts: OkHttp, kotlinx-coroutines-android,
 * lifecycle-viewmodel-ktx, activity-compose (trình chọn tệp), Compose Material3.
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
