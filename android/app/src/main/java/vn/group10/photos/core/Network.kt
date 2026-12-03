package vn.group10.photos.core

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.asStateFlow
import okhttp3.OkHttpClient
import retrofit2.Retrofit
import vn.group10.photos.BuildConfig

/** Auth calls update() after sign-in, token refresh or logout. Tokens stay in memory. */
data class Session(val owner: String, val accessToken: String, val scope: java.util.UUID = java.util.UUID.randomUUID())
object Network {
    private val mutableSession = MutableStateFlow<Session?>(null)
    val session = mutableSession.asStateFlow()
    @Synchronized fun update(value: Session?) {
        val before = mutableSession.value
        mutableSession.value = if (before != null && before.owner == value?.owner) value.copy(scope = before.scope) else value
    }
    val api: Retrofit = Retrofit.Builder().baseUrl(BuildConfig.API_BASE_URL)
        .client(OkHttpClient.Builder().followRedirects(false).followSslRedirects(false).build()).build()
}
