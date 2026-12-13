package vn.group10.photos.core

import java.io.IOException
import java.util.UUID
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.HttpUrl
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject

class ApiException(val code: String, val status: Int, val retryable: Boolean, message: String) : IOException(message)

class ApiTransport(
    private val client: OkHttpClient = Network.client,
    private val baseUrl: HttpUrl = Network.baseUrl,
    private val scope: UUID? = Network.session.value?.scope,
) {
    suspend fun call(path: String, method: String = "GET", body: JSONObject? = null): JSONObject = withContext(Dispatchers.IO) {
        val builder = Request.Builder().url(baseUrl.resolve(path)!!)
        scope?.let { builder.tag(SessionScope::class.java, SessionScope(it)) }
        val payload = body?.toString()?.toRequestBody("application/json; charset=utf-8".toMediaType())
        builder.method(method, payload)
        client.newCall(builder.build()).execute().use { response ->
            val text = response.body?.string().orEmpty()
            val json = runCatching { JSONObject(text) }.getOrNull()
            if (!response.isSuccessful) throw ApiException(json?.optString("code").orEmpty(), response.code,
                json?.optBoolean("retryable") ?: (response.code >= 500),
                json?.optString("message")?.takeIf { it.isNotBlank() } ?: "Máy chủ chưa thực hiện được yêu cầu.")
            json ?: throw IOException("Phản hồi không đúng định dạng.")
        }
    }
}

fun JSONArray.strings(): List<String> = (0 until length()).map { getString(it) }
fun JSONObject.strings(key: String): List<String> = optJSONArray(key)?.strings().orEmpty()
fun JSONObject.text(key: String): String = if (isNull(key)) "" else optString(key)
fun newRequestId(): String = UUID.randomUUID().toString()
fun requestBody(id: String = newRequestId()) = JSONObject().put("requestId", id)
fun Throwable.userMessage(): String = when (this) {
    is ApiException -> when (code) {
        "ALBUM_NAME_EXISTS", "DUPLICATE_ALBUM_NAME" -> "Tên album đã tồn tại. Hãy chọn tên khác."
        "PHOTO_UNAVAILABLE", "PHOTO_NOT_AVAILABLE" -> "Một số ảnh không còn khả dụng. Hãy chọn lại ảnh."
        "PROPOSAL_VERSION_CONFLICT", "VERSION_CONFLICT" -> "Đề xuất đã thay đổi. Hãy tải lại và kiểm tra trước khi xác nhận."
        "PROPOSAL_EXPIRED" -> "Đề xuất đã hết hạn. Hãy tạo đề xuất mới."
        "IDEMPOTENCY_CONFLICT" -> "Yêu cầu không khớp với lần gửi trước. Vui lòng tải lại dữ liệu."
        "INVALID_PHOTO_SELECTION" -> "Hãy chọn danh sách ảnh hợp lệ, không lặp."
        "RATE_LIMITED" -> "Bạn thao tác quá nhanh. Vui lòng thử lại sau."
        else -> message ?: "Không thực hiện được yêu cầu."
    }
    is IOException -> "Mất kết nối. Bạn có thể thử lại."
    else -> "Không đọc được dữ liệu. Vui lòng thử lại."
}
