package vn.group10.photos.feature.library.model

import java.util.UUID

/**
 * Một lượt tải do người dùng chọn. requestId và itemId được sinh MỘT lần khi chọn ảnh và giữ nguyên
 * khi gửi lại, để Backend trả đúng kết quả cũ (không giữ chỗ hay lưu ảnh lần hai).
 *
 * sourceKey là định danh cục bộ của tệp (ví dụ content Uri dạng chuỗi), không gửi lên server.
 */
data class UploadSession(
    val requestId: String,
    val entries: List<Entry>,
) {
    data class Entry(val itemId: String, val sourceKey: String, val name: String, val sizeBytes: Long)

    companion object {
        fun create(files: List<SelectedFile>, newId: () -> String = { UUID.randomUUID().toString() }): UploadSession {
            require(files.isNotEmpty()) { "Cần chọn ít nhất một ảnh" }
            return UploadSession(newId(), files.map { Entry(newId(), it.sourceKey, it.name, it.sizeBytes) })
        }
    }
}

data class SelectedFile(val sourceKey: String, val name: String, val sizeBytes: Long)

/** Trạng thái hiển thị từng mục trên màn tải ảnh. */
data class UploadRow(
    val itemId: String,
    val name: String,
    val sizeBytes: Long,
    val status: UploadItemStatus,
    val photoId: String? = null,
    val error: ApiError? = null,
) {
    /** Cho đối chiếu lại lỗi server sau khi người dùng xử lý quota hoặc lượt truyền khác đã kết thúc. */
    val canRetry: Boolean get() = status != UploadItemStatus.STORED && when (error?.code) {
        null, "QUOTA_EXCEEDED", "UPLOAD_ITEM_CONFLICT" -> true
        else -> error?.retryable == true
    }
}

object UploadPlanner {
    /** Trùng MAX_ITEMS_PER_REQUEST của Backend (api/library/service.py). */
    const val MAX_ITEMS_PER_BATCH = 100

    /**
     * Mục cần truyền byte, quyết định theo trạng thái SERVER vừa đối chiếu (không theo lỗi cục bộ):
     * PENDING (byte chưa tới server, kể cả khi lần PUT trước mất mạng) và FAILED đều gửi;
     * STORED không bao giờ gửi lại; UPLOADING đang thuộc một lượt truyền khác còn hiệu lực nên bỏ qua
     * (server tự rào lượt chết rồi chuyển FAILED, lần thử lại sau sẽ gửi).
     * excluded: mục bị từ chối ngay trên máy (ví dụ định dạng không hỗ trợ).
     */
    fun itemsToSend(rows: List<UploadRow>, excluded: Set<String> = emptySet()): List<UploadRow> = rows.filter {
        it.itemId !in excluded && it.canRetry && (it.status == UploadItemStatus.PENDING || it.status == UploadItemStatus.FAILED)
    }

    /** Hàng hiển thị khi chưa đối chiếu được với server (giữ chỗ mất phản hồi/mất mạng). */
    fun unconfirmedRows(session: UploadSession, error: ApiError): List<UploadRow> = session.entries.map {
        UploadRow(it.itemId, it.name, it.sizeBytes, UploadItemStatus.FAILED, null, error)
    }

    fun rowsFrom(batch: UploadBatch): List<UploadRow> = batch.items.map {
        UploadRow(it.itemId, it.name, it.sizeBytes, it.status, it.photoId, it.error)
    }

    /** Ghép kết quả mới của một mục vào danh sách, giữ nguyên thứ tự. */
    fun replace(rows: List<UploadRow>, updated: UploadRow): List<UploadRow> =
        rows.map { if (it.itemId == updated.itemId) updated else it }

    fun summary(rows: List<UploadRow>): String {
        val stored = rows.count { it.status == UploadItemStatus.STORED }
        val failed = rows.count { it.status == UploadItemStatus.FAILED }
        return when {
            failed == 0 && stored == rows.size -> "Đã lưu $stored ảnh"
            failed > 0 -> "Đã lưu $stored/${rows.size} ảnh, $failed ảnh lỗi"
            else -> "Đang tải $stored/${rows.size} ảnh"
        }
    }
}
