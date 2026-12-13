package vn.group10.photos.feature.auth

import org.json.JSONObject
import vn.group10.photos.core.*
import vn.group10.photos.feature.library.model.Quota

class AuthRepository(private val api: ApiTransport = ApiTransport(scope = null)) {
    suspend fun login(email: String, password: String): Session {
        val result = api.call("auth/login", "POST", JSONObject().put("email", email.trim()).put("password", password))
        return Session(result.getString("sessionId"), result.getString("accessToken"),
            refreshToken = result.getString("refreshToken"), email = email.trim())
    }
    suspend fun account() = api.call("me")
    suspend fun quota(): Quota {
        val result = api.call("me/quota")
        return Quota(result.getLong("usedBytes"), result.getLong("reservedBytes"),
            result.getLong("limitBytes"), result.getLong("availableBytes"))
    }
    suspend fun logout() { api.call("auth/logout", "POST", JSONObject()) }
}
