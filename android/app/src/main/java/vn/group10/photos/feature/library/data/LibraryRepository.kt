package vn.group10.photos.feature.library.data

import java.io.InputStream
import vn.group10.photos.feature.library.model.LibraryResult
import vn.group10.photos.feature.library.model.Photo
import vn.group10.photos.feature.library.model.PhotoPage
import vn.group10.photos.feature.library.model.Quota
import vn.group10.photos.feature.library.model.SignedUrl
import vn.group10.photos.feature.library.model.UploadBatch
import vn.group10.photos.feature.library.model.UploadItem
import vn.group10.photos.feature.library.model.UploadSession

/** Nguồn byte của một mục; Android dùng ContentResolver, test dùng mảng byte. */
fun interface UploadSource {
    fun open(sourceKey: String): InputStream
}

/** Cổng dữ liệu của feature thư viện. Owner luôn lấy từ phiên ở Backend, không gửi từ app. */
interface LibraryRepository {
    suspend fun reserve(session: UploadSession): LibraryResult<UploadBatch>

    suspend fun uploadItem(
        session: UploadSession,
        entry: UploadSession.Entry,
        contentType: String,
        source: UploadSource,
    ): LibraryResult<UploadItem>

    suspend fun listPhotos(cursor: String?, limit: Int = 30, collection: String = "all"): LibraryResult<PhotoPage>

    suspend fun editPhoto(photoId: String, name: String? = null, favorite: Boolean? = null): LibraryResult<Photo>
    suspend fun deletePhoto(photoId: String, requestId: String): LibraryResult<Unit>

    suspend fun getPhoto(photoId: String): LibraryResult<Photo>

    suspend fun photoUrl(photoId: String, variant: String): LibraryResult<SignedUrl>

    suspend fun quota(): LibraryResult<Quota>
}

/** Loại MIME theo đuôi tên; Backend vẫn kiểm nội dung thật. */
fun contentTypeFor(name: String): String? = when (name.substringAfterLast('.', "").lowercase()) {
    "jpg", "jpeg" -> "image/jpeg"
    "png" -> "image/png"
    else -> null
}
