package vn.group10.photos.feature.auth

import java.io.IOException
import java.util.UUID
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import okhttp3.HttpUrl
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import vn.group10.photos.core.*

sealed interface GoogleLoginResult {
    data class SignedIn(val session: Session) : GoogleLoginResult
    data class LinkRequired(val challengeId: String, val maskedEmail: String, val expiresAt: String) : GoogleLoginResult
}

class GoogleRepository(
    private val client: OkHttpClient = Network.client,
    private val baseUrl: HttpUrl = Network.baseUrl,
) {
    suspend fun login(idToken: String): GoogleLoginResult = exchange("auth/google", JSONObject().put("idToken", idToken))

    suspend fun link(challengeId: String, password: String): GoogleLoginResult = exchange("auth/google/link",
        JSONObject().put("linkChallengeId", challengeId).put("password", password))

    private suspend fun exchange(path: String, body: JSONObject): GoogleLoginResult = withContext(Dispatchers.IO) {
        val request = Request.Builder().url(baseUrl.resolve(path)!!)
            .post(body.toString().toRequestBody("application/json".toMediaType())).build()
        client.newCall(request).execute().use { response ->
            val json = runCatching { JSONObject(response.body?.string().orEmpty()) }.getOrNull()
                ?: throw IOException("Phản hồi không đúng định dạng.")
            if (response.code == 409 && path == "auth/google" && json.optString("code") == "LINK_REQUIRED") {
                val challenge = json.getString("linkChallengeId")
                UUID.fromString(challenge)
                return@withContext GoogleLoginResult.LinkRequired(challenge, json.getString("maskedEmail"), json.getString("expiresAt"))
            }
            if (!response.isSuccessful) throw ApiException(json.optString("code"), response.code,
                json.optBoolean("retryable", response.code >= 500), json.optString("message", "Chưa đăng nhập được Google."))
            GoogleLoginResult.SignedIn(Session(json.getString("sessionId"), json.getString("accessToken"),
                refreshToken = json.getString("refreshToken")))
        }
    }
}
