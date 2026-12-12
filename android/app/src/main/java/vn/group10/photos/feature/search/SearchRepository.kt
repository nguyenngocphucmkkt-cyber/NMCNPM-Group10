package vn.group10.photos.feature.search

import java.io.IOException
import java.util.UUID
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.RequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.ResponseBody
import org.json.JSONArray
import org.json.JSONException
import org.json.JSONObject
import retrofit2.Response
import retrofit2.http.*
import vn.group10.photos.core.Network
import vn.group10.photos.core.SessionScope
import vn.group10.photos.core.text

data class Conditions(val description: String = "", val ocr: String = "", val province: String = "",
    val from: String = "", val to: String = "", val captured: Boolean = false) {
    val validDates get() = from.isBlank() || to.isBlank() || from <= to
    fun ready() = validDates && listOf(description, ocr, province, from, to).any { it.isNotBlank() }
    fun json() = JSONObject().apply {
        put("timeType", if (captured) "CAPTURED" else "UPLOADED")
        mapOf("contentText" to description, "ocrKeyword" to ocr, "provinceCode" to province,
            "dateFrom" to from, "dateTo" to to).forEach { (key, value) ->
            if (value.isNotBlank()) put(key, value.trim())
        }
    }
}

data class SearchAttempt(val fields: Conditions, val partial: Boolean = false, val id: UUID = UUID.randomUUID())
data class Hit(val id: String, val position: Int, val available: Boolean)
data class SearchPage(val id: String, val hits: List<Hit>, val next: Int?, val partial: Boolean, val total: Int,
    val missing: Set<String> = emptySet(), val historySaved: Boolean = true)
data class HistoryItem(val id: String, val label: String, val criteria: Conditions? = null)
class ApiFailure(val code: String, message: String): IOException(message)
interface SearchApi {
    @POST("searches")
    suspend fun search(@Header("Authorization") token: String, @Body input: RequestBody, @Tag scope: SessionScope? = null): Response<ResponseBody>
    @GET("searches")
    suspend fun history(@Header("Authorization") token: String, @Tag scope: SessionScope? = null): Response<ResponseBody>
    @DELETE("searches/{id}")
    suspend fun delete(@Header("Authorization") token: String, @Path("id") id: String, @Tag scope: SessionScope? = null): Response<ResponseBody>
    @GET("searches/{id}")
    suspend fun page(@Header("Authorization") token: String, @Path("id") id: String, @Query("offset") offset: Int, @Tag scope: SessionScope? = null): Response<ResponseBody>
}
class SearchRepository(token: String, private val api: SearchApi = Network.api.create(SearchApi::class.java)) {
    private val auth = "Bearer "+token
    private val scope = Network.session.value?.scope?.let(::SessionScope)
    private fun read(response: Response<ResponseBody>): String {
        if (!response.isSuccessful) {
            val error = response.errorBody()?.use { runCatching { JSONObject(it.string()) }.getOrNull() }
            val wait = response.headers()["Retry-After"]?.toLongOrNull()
            val message = error?.optString("message")?.takeIf { it.isNotBlank() }
                ?: "Không đọc được dữ liệu (HTTP ${response.code()})."
            throw ApiFailure(error?.optString("code").orEmpty(),
                if (response.code() == 429 && wait != null) "$message Thử lại sau $wait giây." else message)
        }
        return response.body()?.use { it.string() } ?: throw IOException("Phản hồi trống.")
    }
    private fun decode(text: String): SearchPage {
        val data = JSONObject(text)
        val items = data.getJSONArray("items")
        val hits = (0 until items.length()).map {
            val row=items.getJSONObject(it)
            Hit(row.getString("photoId"),row.getInt("position"),row.getBoolean("available"))
        }
        return SearchPage(data.getString("searchId"),hits,if (data.isNull("nextOffset")) null else data.getInt("nextOffset"),
            data.getString("status")=="PARTIAL", data.getInt("total"),
            data.optJSONArray("missing")?.let { values -> (0 until values.length()).map(values::getString).toSet() }.orEmpty(),
            data.optBoolean("historySaved", true))
    }
    suspend fun search(attempt: SearchAttempt): SearchPage {
        val body=JSONObject().put("requestId",attempt.id.toString()).put("criteria",attempt.fields.json())
            .put("allowPartial",attempt.partial)
        return decode(read(api.search(auth,body.toString().toRequestBody("application/json".toMediaType()), scope)))
    }
    suspend fun page(id:String,offset:Int) = decode(read(api.page(auth,id,offset,scope)))
    suspend fun delete(id: String) {
        try { read(api.delete(auth, id, scope)) }
        catch (e: ApiFailure) { if (e.code != "NOT_FOUND") throw e }
    }
    suspend fun history(): List<HistoryItem> {
        val items=JSONArray(read(api.history(auth,scope)))
        return (0 until items.length()).map {
            val row=items.getJSONObject(it)
            val fields=row.getJSONObject("criteria")
            val label=listOf("contentText","ocrKeyword","provinceCode","dateFrom","dateTo")
                .filterNot(fields::isNull).joinToString(" · ") { fields.getString(it) }
            HistoryItem(row.getString("searchId"), label, Conditions(fields.text("contentText"), fields.text("ocrKeyword"),
                fields.text("provinceCode"), fields.text("dateFrom"), fields.text("dateTo"), fields.text("timeType") == "CAPTURED"))
        }
    }
}
