package vn.group10.photos.feature.auth

import java.time.OffsetDateTime
import org.json.JSONObject
import vn.group10.photos.core.ApiTransport

data class RegistrationChallenge(val id: String, val email: String, val expiresAt: Long, val resendAt: Long)

class RegistrationForm(val name: String, val email: String, val password: String, val confirmation: String)

class RegistrationRepository(private val api: ApiTransport = ApiTransport(scope = null)) {
    suspend fun start(form: RegistrationForm, requestId: String): RegistrationChallenge =
        challenge(api.call("auth/register", "POST", JSONObject()
            .put("requestId", requestId).put("displayName", form.name).put("email", form.email)
            .put("password", form.password).put("passwordConfirmation", form.confirmation)))

    suspend fun resend(challengeId: String, requestId: String): RegistrationChallenge =
        challenge(api.call("auth/register/resend", "POST", JSONObject()
            .put("challengeId", challengeId).put("requestId", requestId)))

    suspend fun verify(challengeId: String, code: String) {
        val response = api.call("auth/register/verify", "POST", JSONObject()
            .put("challengeId", challengeId).put("code", code))
        check(response.getBoolean("registered"))
    }

    private fun challenge(json: JSONObject) = RegistrationChallenge(
        json.getString("challengeId"), json.getString("email"),
        OffsetDateTime.parse(json.getString("expiresAt")).toInstant().toEpochMilli(),
        OffsetDateTime.parse(json.getString("resendAvailableAt")).toInstant().toEpochMilli(),
    )
}
