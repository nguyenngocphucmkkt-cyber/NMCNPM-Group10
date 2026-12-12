package vn.group10.photos.feature.library.data

import java.io.FilterInputStream
import java.io.IOException
import java.io.InputStream
import java.util.UUID
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.HttpUrl
import okhttp3.MediaType
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import okio.BufferedSink
import okio.source
import org.json.JSONArray
import org.json.JSONObject
import vn.group10.photos.core.Network
import vn.group10.photos.core.SessionScope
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
import vn.group10.photos.feature.library.model.UploadSession

/**
 * Gọi REST /v1 của thư viện bằng OkHttp. client dùng chung của app (đã gắn access token,
 * header ngrok-skip-browser-warning và timeout); baseUrl trỏ tới .../v1/ từ local.properties.
 * Byte ảnh được stream từ UploadSource, không đọc cả tệp vào RAM.
 */
class ApiLibraryRepository(
    private val client: OkHttpClient,
    private val baseUrl: HttpUrl,
    private val currentScope: () -> UUID? = { Network.session.value?.scope },
) : LibraryRepository {
    private val json = "application/json; charset=utf-8".toMediaType()
    // Giữ phạm vi ban đầu: repository cũ không được chuyển sang tài khoản vừa đăng nhập.
    private val scope = currentScope()

    private fun sessionChanged() = currentScope() != scope

    private fun sessionError() = LibraryResult.Failure(
        ApiError("SESSION_CHANGED", "Phiên đăng nhập đã thay đổi. Hãy mở lại thư viện.", false), null,
    )

    private fun url(path: String, query: Map<String, String?> = emptyMap()): HttpUrl {
        val builder = baseUrl.newBuilder()
        path.trim('/').split('/').forEach { builder.addPathSegment(it) }
        query.forEach { (key, value) -> if (value != null) builder.addQueryParameter(key, value) }
        return builder.build()
    }

    private suspend fun <T> call(request: Request, parse: (JSONObject) -> T): LibraryResult<T> =
        withContext(Dispatchers.IO) {
            if (sessionChanged()) return@withContext sessionError()
            try {
                val bound = request.newBuilder().apply { scope?.let {
                    tag(SessionScope::class.java, SessionScope(it))
                } }.build()
                client.newCall(bound).execute().use { response ->
                    if (sessionChanged()) return@withContext sessionError()
                    val text = response.body?.string().orEmpty()
                    if (sessionChanged()) return@withContext sessionError()
                    if (response.isSuccessful) {
                        LibraryResult.Ok(parse(JSONObject(text)))
                    } else {
                        LibraryResult.Failure(parseError(text, response.code), response.code)
                    }
                }
            } catch (error: SourceUnavailable) {
                LibraryResult.Failure(
                    ApiError("SOURCE_UNAVAILABLE", "Không đọc được ảnh đã chọn. Hãy chọn lại ảnh.", false), null,
                )
            } catch (error: IOException) {
                // Mất mạng: cho thử lại; gửi lại cùng requestId/itemId không tạo bản sao.
                if (sessionChanged()) sessionError()
                else LibraryResult.Failure(ApiError("NETWORK_ERROR", "Không kết nối được máy chủ.", true), null)
            } catch (error: org.json.JSONException) {
                LibraryResult.Failure(ApiError("BAD_RESPONSE", "Phản hồi không đúng định dạng.", false), null)
            } catch (error: IllegalArgumentException) {
                // Enum lạ (ví dụ trạng thái mới phía server): báo lỗi thay vì làm sập coroutine của ViewModel.
                LibraryResult.Failure(ApiError("BAD_RESPONSE", "Phản hồi không đúng định dạng.", false), null)
            }
        }

    override suspend fun reserve(session: UploadSession): LibraryResult<UploadBatch> {
        val items = JSONArray()
        session.entries.forEach {
            items.put(JSONObject().put("itemId", it.itemId).put("name", it.name).put("sizeBytes", it.sizeBytes))
        }
        val body = JSONObject().put("requestId", session.requestId).put("items", items).toString().toRequestBody(json)
        return call(Request.Builder().url(url("uploads")).post(body).build(), ::parseBatch)
    }

    override suspend fun uploadItem(
        session: UploadSession,
        entry: UploadSession.Entry,
        contentType: String,
        source: UploadSource,
    ): LibraryResult<UploadItem> {
        val body = StreamBody(contentType.toMediaType(), entry.sizeBytes) { source.open(entry.sourceKey) }
        val request = Request.Builder().url(url("uploads/${session.requestId}/items/${entry.itemId}")).put(body).build()
        return call(request) { result ->
            val photo = parsePhoto(result.getJSONObject("photo"))
            UploadItem(entry.itemId, photo.name, photo.sizeBytes, UploadItemStatus.STORED, photo.photoId, null)
        }
    }

    override suspend fun listPhotos(cursor: String?, limit: Int, collection: String): LibraryResult<PhotoPage> =
        call(Request.Builder().url(url("photos", mapOf("cursor" to cursor, "limit" to limit.toString(), "collection" to collection.takeUnless { it == "all" }))).build()) {
            val array = it.getJSONArray("items")
            PhotoPage((0 until array.length()).map { i -> parsePhoto(array.getJSONObject(i)) }, it.optStringOrNull("nextCursor"))
        }

    override suspend fun editPhoto(photoId: String, name: String?, favorite: Boolean?): LibraryResult<Photo> {
        val body = JSONObject().apply {
            if (name != null) put("name", name)
            if (favorite != null) put("isFavorite", favorite)
        }.toString().toRequestBody(json)
        return call(Request.Builder().url(url("photos/$photoId")).patch(body).build(), ::parsePhoto)
    }

    override suspend fun deletePhoto(photoId: String, requestId: String): LibraryResult<Unit> =
        call(Request.Builder().url(url("photos/$photoId", mapOf("requestId" to requestId))).delete().build()) { Unit }

    override suspend fun getPhoto(photoId: String): LibraryResult<Photo> =
        call(Request.Builder().url(url("photos/$photoId")).build(), ::parsePhoto)

    override suspend fun photoUrl(photoId: String, variant: String): LibraryResult<SignedUrl> =
        call(Request.Builder().url(url("photos/$photoId/url", mapOf("variant" to variant))).build()) {
            SignedUrl(it.getString("photoId"), it.getString("variant"), it.getString("url"), it.getString("expiresAt"), it.optString("name"))
        }

    override suspend fun quota(): LibraryResult<Quota> =
        call(Request.Builder().url(url("me/quota")).build(), ::parseQuota)

    /** Thân PUT có độ dài biết trước, mở luồng mới mỗi lần OkHttp ghi (kể cả khi tự gửi lại). */
    private class StreamBody(
        private val type: MediaType,
        private val length: Long,
        private val open: () -> InputStream,
    ) : RequestBody() {
        override fun contentType() = type
        override fun contentLength() = length
        override fun writeTo(sink: BufferedSink) {
            val input = sourceOperation(open)
            val guarded = object : FilterInputStream(input) {
                override fun read(): Int = sourceOperation { input.read() }
                override fun read(bytes: ByteArray, offset: Int, count: Int): Int =
                    sourceOperation { input.read(bytes, offset, count) }
                override fun close() = sourceOperation { input.close() }
            }
            guarded.source().use { sink.writeAll(it) }
        }
    }

    private class SourceUnavailable(cause: Exception) : IOException("Selected image is unavailable", cause)

    companion object {
        private fun <T> sourceOperation(block: () -> T): T = try {
            block()
        } catch (error: IOException) {
            throw SourceUnavailable(error)
        } catch (error: SecurityException) {
            throw SourceUnavailable(error)
        }
        fun parseError(text: String, status: Int): ApiError = try {
            val body = JSONObject(text)
            ApiError(body.getString("code"), body.getString("message"), body.getBoolean("retryable"))
        } catch (error: org.json.JSONException) {
            ApiError("HTTP_$status", "Máy chủ trả lỗi HTTP $status.", status >= 500)
        }

        fun parseQuota(o: JSONObject) = Quota(
            o.getLong("usedBytes"), o.getLong("reservedBytes"), o.getLong("limitBytes"), o.getLong("availableBytes"))

        fun parsePhoto(o: JSONObject) = Photo(
            photoId = o.getString("photoId"),
            name = o.getString("name"),
            isFavorite = o.optBoolean("isFavorite", false),
            sizeBytes = o.getLong("sizeBytes"),
            metadataStatus = ProcessingStatus.valueOf(o.getString("metadataStatus")),
            ocrStatus = ProcessingStatus.valueOf(o.getString("ocrStatus")),
            embeddingStatus = ProcessingStatus.valueOf(o.getString("embeddingStatus")),
            uploadedAt = o.getString("uploadedAt"),
            capturedAt = o.optStringOrNull("capturedAt"),
            provinceCode = o.optStringOrNull("provinceCode"),
            thumbnailAvailable = o.getBoolean("thumbnailAvailable"),
        )

        fun parseBatch(o: JSONObject): UploadBatch {
            val array = o.getJSONArray("items")
            val items = (0 until array.length()).map { index ->
                val item = array.getJSONObject(index)
                UploadItem(
                    itemId = item.getString("itemId"),
                    name = item.getString("name"),
                    sizeBytes = item.getLong("sizeBytes"),
                    status = UploadItemStatus.valueOf(item.getString("status")),
                    photoId = item.optStringOrNull("photoId"),
                    error = item.optJSONObject("error")?.let {
                        ApiError(it.getString("code"), it.getString("message"), it.getBoolean("retryable"))
                    },
                )
            }
            return UploadBatch(o.getString("requestId"), o.getString("status"), items, parseQuota(o.getJSONObject("quota")))
        }

        private fun JSONObject.optStringOrNull(key: String): String? = if (isNull(key)) null else optString(key)
    }
}
