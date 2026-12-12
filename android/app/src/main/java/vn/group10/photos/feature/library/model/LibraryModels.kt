package vn.group10.photos.feature.library.model

/**
 * Mô hình hiển thị của thư viện theo contracts/openapi/library.yaml.
 * Không chứa URL Storage cố định: URL có hạn được xin lại mỗi lần cần xem.
 */
enum class ProcessingStatus { PENDING, RUNNING, SUCCEEDED, FAILED }

enum class UploadItemStatus { PENDING, UPLOADING, STORED, FAILED }

data class ApiError(val code: String, val message: String, val retryable: Boolean)

data class Quota(val usedBytes: Long, val reservedBytes: Long, val limitBytes: Long, val availableBytes: Long) {
    /** Tỉ lệ đã dùng (không tính phần đang giữ chỗ) để vẽ thanh dung lượng. */
    val usedFraction: Float
        get() = if (limitBytes <= 0) 0f else (usedBytes.toFloat() / limitBytes).coerceIn(0f, 1f)
}

data class Photo(
    val photoId: String,
    val name: String,
    val sizeBytes: Long,
    val metadataStatus: ProcessingStatus,
    val ocrStatus: ProcessingStatus,
    val embeddingStatus: ProcessingStatus,
    val uploadedAt: String,
    val capturedAt: String?,
    val provinceCode: String?,
    val thumbnailAvailable: Boolean,
    val isFavorite: Boolean = false,
) {
    private val steps: List<ProcessingStatus> get() = listOf(metadataStatus, ocrStatus, embeddingStatus)

    /** Một bước lỗi không có nghĩa các bước còn lại đã dừng. */
    val hasPendingAnalysis: Boolean get() = steps.any { it == ProcessingStatus.PENDING || it == ProcessingStatus.RUNNING }

    /** Phân biệt "đã lưu" với "tìm được": chỉ tìm được khi cả ba bước phân tích thành công. */
    val analysis: AnalysisState
        get() {
            return when {
                steps.all { it == ProcessingStatus.SUCCEEDED } -> AnalysisState.SEARCHABLE
                steps.any { it == ProcessingStatus.FAILED } -> AnalysisState.ANALYSIS_FAILED
                else -> AnalysisState.ANALYZING
            }
        }
}

enum class AnalysisState(val label: String) {
    ANALYZING("Đã lưu · đang phân tích"),
    SEARCHABLE("Đã lưu · tìm được"),
    ANALYSIS_FAILED("Đã lưu · phân tích lỗi, vẫn xem được ảnh gốc"),
}

data class PhotoPage(val items: List<Photo>, val nextCursor: String?)

data class UploadItem(
    val itemId: String,
    val name: String,
    val sizeBytes: Long,
    val status: UploadItemStatus,
    val photoId: String?,
    val error: ApiError?,
)

data class UploadBatch(
    val requestId: String,
    val status: String,
    val items: List<UploadItem>,
    val quota: Quota,
)

data class SignedUrl(val photoId: String, val variant: String, val url: String, val expiresAt: String, val name: String = "")

/** Kết quả gọi API: thành công hoặc lỗi theo hợp đồng {code,message,retryable}. */
sealed interface LibraryResult<out T> {
    data class Ok<T>(val value: T) : LibraryResult<T>
    data class Failure(val error: ApiError, val httpStatus: Int?) : LibraryResult<Nothing>
}

fun formatBytes(bytes: Long): String {
    val units = listOf("B", "KB", "MB", "GB")
    var value = bytes.toDouble()
    var unit = 0
    while (value >= 1024 && unit < units.lastIndex) {
        value /= 1024
        unit++
    }
    return if (unit == 0) "$bytes B" else String.format(java.util.Locale.ROOT, "%.1f %s", value, units[unit])
}
