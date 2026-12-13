package vn.group10.photos.core

import java.util.UUID
import java.util.concurrent.TimeUnit
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import okhttp3.HttpUrl
import okhttp3.HttpUrl.Companion.toHttpUrl
import okhttp3.Interceptor
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.Response
import okhttp3.ResponseBody.Companion.toResponseBody
import org.json.JSONObject
import retrofit2.Retrofit
import vn.group10.photos.BuildConfig

data class Session(
    val owner: String,
    val accessToken: String,
    val scope: UUID = UUID.randomUUID(),
    val refreshToken: String = "",
    val displayName: String = "",
    val email: String = "",
)

class SessionState {
    private val mutable = MutableStateFlow<Session?>(null)
    private var storage: SessionStorage? = null

    @Synchronized fun initialize(store: SessionStorage) {
        if (storage != null) return
        mutable.value = store.read()
        storage = store
    }
    val flow = mutable.asStateFlow()
    val value get() = mutable.value

    @Synchronized fun update(value: Session?) {
        val before = mutable.value
        val next = if (before != null && before.owner == value?.owner) value.copy(scope = before.scope) else value
        if (before != next) {
            storage?.write(next?.takeIf { it.refreshToken.isNotBlank() })
            mutable.value = next
        }
    }

    @Synchronized fun replace(scope: UUID, value: Session?) {
        if (mutable.value?.scope == scope) update(value)
    }
}

data class SessionScope(val value: UUID)

/** The lock covers the refresh response: rotated refresh tokens must never be reused. */
class SessionInterceptor(private val baseUrl: HttpUrl, private val sessions: SessionState) : Interceptor {
    private val refreshLock = Any()
    private fun isApi(url: HttpUrl) = url.host == baseUrl.host && url.port == baseUrl.port && url.scheme == baseUrl.scheme

    override fun intercept(chain: Interceptor.Chain): Response {
        val original = chain.request()
        if (!isApi(original.url)) return chain.proceed(original.newBuilder().removeHeader("Authorization")
            .removeHeader("ngrok-skip-browser-warning").build())
        val start = sessions.value
        val bound = original.tag(SessionScope::class.java)
        if (bound != null && start?.scope != bound.value) throw java.io.IOException("Phiên đã thay đổi.")
        val publicAuth = listOf("auth/login", "auth/refresh", "auth/google", "auth/google/link",
            "auth/register", "auth/register/resend", "auth/register/verify")
            .any { original.url == baseUrl.resolve(it) }
        fun authorized(token: String?) = original.newBuilder().header("ngrok-skip-browser-warning", "true").apply {
            if (publicAuth) removeHeader("Authorization")
            else if (token != null) header("Authorization", "Bearer $token")
        }.build()
        val response = chain.proceed(authorized(start?.accessToken))
        if (response.code != 401 || publicAuth || start == null) return response
        val rejectedBody = response.body?.let { it.bytes().toResponseBody(it.contentType()) }
        response.close()
        val rejected = response.newBuilder().body(rejectedBody).build()
        val token = synchronized(refreshLock) {
            val current = sessions.value
            when {
                current == null || current.scope != start.scope -> null
                current.accessToken != start.accessToken -> current.accessToken
                current.refreshToken.isEmpty() -> { sessions.replace(start.scope, null); null }
                else -> {
                    try {
                        val body = JSONObject().put("refreshToken", current.refreshToken).toString()
                            .toRequestBody("application/json".toMediaType())
                        val refresh = Request.Builder().url(baseUrl.resolve("auth/refresh")!!)
                            .header("ngrok-skip-browser-warning", "true").post(body).build()
                        chain.proceed(refresh).use { result ->
                            // Only a rejected refresh token ends the session; a busy server or lost network does not.
                            if (result.code == 401) { sessions.replace(start.scope, null); return@synchronized null }
                            if (!result.isSuccessful) throw java.io.IOException("Refresh failed")
                            val json = JSONObject(result.body!!.string())
                            val renewed = current.copy(accessToken = json.getString("accessToken"), refreshToken = json.getString("refreshToken"))
                            sessions.replace(start.scope, renewed)
                            renewed.accessToken.takeIf { sessions.value?.scope == start.scope }
                        }
                    } catch (e: org.json.JSONException) { throw java.io.IOException("Refresh failed", e) }
                }
            }
        }
        if (token == null) return rejected
        rejected.close()
        return chain.proceed(authorized(token)).also { if (it.code == 401) sessions.replace(start.scope, null) }
    }
}

object Network {
    val sessions = SessionState()
    val session = sessions.flow
    fun update(value: Session?) = sessions.update(value)
    val baseUrl = BuildConfig.API_BASE_URL.toHttpUrl()
    val client: OkHttpClient = OkHttpClient.Builder()
        .connectTimeout(15, TimeUnit.SECONDS).readTimeout(90, TimeUnit.SECONDS).writeTimeout(90, TimeUnit.SECONDS)
        .followRedirects(false).followSslRedirects(false)
        .addInterceptor(SessionInterceptor(baseUrl, sessions)).build()
    val api: Retrofit = Retrofit.Builder().baseUrl(baseUrl).client(client).build()
}
