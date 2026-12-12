package vn.group10.photos.feature.library.data

import java.util.UUID
import vn.group10.photos.feature.library.model.ApiError
import vn.group10.photos.feature.library.model.LibraryResult
import vn.group10.photos.feature.library.model.Photo
import vn.group10.photos.feature.library.model.PhotoPage
import vn.group10.photos.feature.library.model.ProcessingStatus
import vn.group10.photos.feature.library.model.Quota
import vn.group10.photos.feature.library.model.SignedUrl
import vn.group10.photos.feature.library.model.UploadBatch
import vn.group10.photos.feature.library.model.UploadItem
import vn.group10.photos.feature.library.model.UploadItemStatus
import vn.group10.photos.feature.library.model.UploadPlanner
import vn.group10.photos.feature.library.model.UploadSession

/**
 * FAKE repository trong bộ nhớ, CHỈ dùng cho test/dev UI. Mọi màn hình dùng bản này phải hiển thị
 * nhãn "Dữ liệu giả"; kết quả không được dùng làm bằng chứng gọi API thật.
 * failNextUploadOf: tên tệp sẽ lỗi tạm thời một lần để thử luồng "chỉ gửi lại mục lỗi".
 * Mô phỏng mạng (mỗi cờ dùng một lần):
 *  - dropUploadOf: PUT mất mạng TRƯỚC khi tới server (server vẫn PENDING).
 *  - loseUploadResponseOf: server đã lưu nhưng phản hồi mất (server STORED, app nhận lỗi mạng).
 *  - dropNextReserve / loseNextReserveResponse: tương tự cho POST /uploads.
 */
class FakeLibraryRepository(
    private val limitBytes: Long = 100L * 1024 * 1024,
    var failNextUploadOf: MutableSet<String> = mutableSetOf(),
) : LibraryRepository {
    private val items = linkedMapOf<String, UploadItem>()
    private val reservations = mutableMapOf<String, Long>()
    private val photos = linkedMapOf<String, Photo>()
    private val requests = mutableMapOf<String, List<String>>()
    var putCalls = 0
        private set
    var reserveCalls = 0
        private set
    var dropUploadOf: MutableSet<String> = mutableSetOf()
    var loseUploadResponseOf: MutableSet<String> = mutableSetOf()
    var dropNextReserve = false
    var loseNextReserveResponse = false
    val photoCount: Int get() = photos.size

    private val networkError = ApiError("NETWORK_ERROR", "Không kết nối được máy chủ.", true)

    /** Giả lập một lượt truyền khác đang giữ mục (server UPLOADING). */
    fun markUploading(itemId: String) {
        items[itemId] = items.getValue(itemId).copy(status = UploadItemStatus.UPLOADING)
    }

    private fun usedBytes() = photos.values.sumOf { it.sizeBytes }

    private fun quotaNow(): Quota {
        val reserved = reservations.values.sum()
        return Quota(usedBytes(), reserved, limitBytes, (limitBytes - usedBytes() - reserved).coerceAtLeast(0))
    }

    override suspend fun reserve(session: UploadSession): LibraryResult<UploadBatch> {
        if (dropNextReserve) {
            dropNextReserve = false
            return LibraryResult.Failure(networkError, null)
        }
        val result = reserveOnServer(session)
        if (loseNextReserveResponse && result is LibraryResult.Ok) {
            loseNextReserveResponse = false
            return LibraryResult.Failure(networkError, null)
        }
        return result
    }

    private fun reserveOnServer(session: UploadSession): LibraryResult<UploadBatch> {
        reserveCalls++
        // Giống validate_items của Backend: một tên sai đuôi hoặc lô quá 100 mục làm hỏng cả lô.
        if (session.entries.size !in 1..UploadPlanner.MAX_ITEMS_PER_BATCH || session.entries.any { contentTypeFor(it.name) == null }) {
            return LibraryResult.Failure(ApiError("INVALID_UPLOAD", "Chỉ nhận tệp .jpg, .jpeg hoặc .png.", false), 422)
        }
        val ids = session.entries.map { it.itemId }
        val existing = requests[session.requestId]
        if (existing == null) {
            val total = session.entries.sumOf { it.sizeBytes }
            if (usedBytes() + reservations.values.sum() + total > limitBytes) {
                return LibraryResult.Failure(ApiError("QUOTA_EXCEEDED", "Không đủ dung lượng còn lại.", false), 507)
            }
            session.entries.forEach {
                items[it.itemId] = UploadItem(it.itemId, it.name, it.sizeBytes, UploadItemStatus.PENDING, null, null)
                reservations[it.itemId] = it.sizeBytes
            }
            requests[session.requestId] = ids
        } else if (existing != ids) {
            return LibraryResult.Failure(ApiError("IDEMPOTENCY_CONFLICT", "Mã yêu cầu đã được dùng.", false), 409)
        }
        val batchItems = ids.map { items.getValue(it) }
        val status = when {
            batchItems.all { it.status == UploadItemStatus.STORED } -> "SUCCEEDED"
            batchItems.any { it.status == UploadItemStatus.PENDING } -> "RUNNING"
            batchItems.any { it.status == UploadItemStatus.STORED } -> "PARTIAL"
            else -> "FAILED"
        }
        return LibraryResult.Ok(UploadBatch(session.requestId, status, batchItems, quotaNow()))
    }

    override suspend fun uploadItem(
        session: UploadSession,
        entry: UploadSession.Entry,
        contentType: String,
        source: UploadSource,
    ): LibraryResult<UploadItem> {
        putCalls++
        if (dropUploadOf.remove(entry.name)) return LibraryResult.Failure(networkError, null)
        val result = uploadOnServer(entry, source)
        if (loseUploadResponseOf.remove(entry.name) && result is LibraryResult.Ok) {
            return LibraryResult.Failure(networkError, null)
        }
        return result
    }

    private fun uploadOnServer(entry: UploadSession.Entry, source: UploadSource): LibraryResult<UploadItem> {
        val current = items[entry.itemId] ?: return LibraryResult.Failure(
            ApiError("UPLOAD_ITEM_NOT_FOUND", "Không tìm thấy mục tải lên.", false), 404)
        if (current.status == UploadItemStatus.STORED) return LibraryResult.Ok(current)
        if (current.status == UploadItemStatus.UPLOADING) {
            return LibraryResult.Failure(ApiError("UPLOAD_ITEM_CONFLICT", "Mục đang được truyền ở kết nối khác.", false), 409)
        }
        val bytes = source.open(entry.sourceKey).use { it.readBytes() }
        if (entry.name in failNextUploadOf) {
            failNextUploadOf.remove(entry.name)
            reservations.remove(entry.itemId)
            val error = ApiError("STORAGE_UNAVAILABLE", "Storage tạm thời không sẵn sàng.", true)
            items[entry.itemId] = current.copy(status = UploadItemStatus.FAILED, error = error)
            return LibraryResult.Failure(error, 503)
        }
        if (bytes.size.toLong() != entry.sizeBytes) {
            val error = ApiError("INVALID_IMAGE", "Số byte khác khai báo.", false)
            items[entry.itemId] = current.copy(status = UploadItemStatus.FAILED, error = error)
            reservations.remove(entry.itemId)
            return LibraryResult.Failure(error, 422)
        }
        if (current.status == UploadItemStatus.FAILED &&
            usedBytes() + reservations.values.sum() + entry.sizeBytes > limitBytes) {
            return LibraryResult.Failure(ApiError("QUOTA_EXCEEDED", "Không đủ dung lượng còn lại.", false), 507)
        }
        reservations.remove(entry.itemId)
        var name = entry.name
        var counter = 1
        while (photos.values.any { it.name == name }) {
            val dot = entry.name.lastIndexOf('.')
            name = if (dot < 0) "${entry.name} ($counter)" else
                "${entry.name.substring(0, dot)} ($counter)${entry.name.substring(dot)}"
            counter++
        }
        val photoId = UUID.randomUUID().toString()
        photos[photoId] = Photo(photoId, name, entry.sizeBytes, ProcessingStatus.PENDING, ProcessingStatus.PENDING,
            ProcessingStatus.PENDING, "2026-12-04T00:00:00+07:00", null, null, false)
        val stored = current.copy(name = name, status = UploadItemStatus.STORED, photoId = photoId, error = null)
        items[entry.itemId] = stored
        return LibraryResult.Ok(stored)
    }

    override suspend fun listPhotos(cursor: String?, limit: Int, collection: String): LibraryResult<PhotoPage> =
        LibraryResult.Ok(PhotoPage(photos.values.reversed().filter { photo ->
            when (collection) {
                "favorites" -> photo.isFavorite
                "memories" -> photo.capturedAt?.let { captured ->
                    val zone = java.time.ZoneId.of("Asia/Ho_Chi_Minh")
                    val date = java.time.OffsetDateTime.parse(captured).atZoneSameInstant(zone).toLocalDate()
                    val now = java.time.LocalDate.now(zone)
                    now.month == date.month && now.dayOfMonth == date.dayOfMonth && now.year - date.year in listOf(1, 2, 5, 10)
                } == true
                else -> true
            }
        }.take(limit), null))

    override suspend fun editPhoto(photoId: String, name: String?, favorite: Boolean?): LibraryResult<Photo> {
        val result = getPhoto(photoId)
        if (result !is LibraryResult.Ok) return result
        val photo = result.value.copy(name = name ?: result.value.name, isFavorite = favorite ?: result.value.isFavorite)
        photos[photoId] = photo
        return LibraryResult.Ok(photo)
    }

    override suspend fun deletePhoto(photoId: String, requestId: String): LibraryResult<Unit> {
        photos.remove(photoId)
        return LibraryResult.Ok(Unit)
    }

    override suspend fun getPhoto(photoId: String): LibraryResult<Photo> = photos[photoId]?.let { LibraryResult.Ok(it) }
        ?: LibraryResult.Failure(ApiError("PHOTO_NOT_FOUND", "Không tìm thấy ảnh có thể truy cập.", false), 404)

    override suspend fun photoUrl(photoId: String, variant: String): LibraryResult<SignedUrl> {
        val photo = photos[photoId]
            ?: return LibraryResult.Failure(ApiError("PHOTO_NOT_FOUND", "Ảnh không khả dụng.", false), 404)
        if (variant == "thumbnail" && !photo.thumbnailAvailable) {
            return LibraryResult.Failure(ApiError("PHOTO_NOT_FOUND", "Ảnh hoặc thumbnail không khả dụng.", false), 404)
        }
        return LibraryResult.Ok(SignedUrl(photoId, variant, "https://fake.invalid/$photoId", "2026-12-04T00:10:00+07:00"))
    }

    override suspend fun quota(): LibraryResult<Quota> = LibraryResult.Ok(quotaNow())
}
