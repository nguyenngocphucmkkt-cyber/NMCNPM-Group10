package vn.group10.photos.feature.auth

import kotlinx.coroutines.test.runTest
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.*
import org.junit.Test
import vn.group10.photos.core.ApiException
import vn.group10.photos.core.Session
import vn.group10.photos.core.SessionInterceptor
import vn.group10.photos.core.SessionState

class GoogleRepositoryTest {
    private val server = MockWebServer().apply { start() }
    private val base = server.url("/v1/")
    private val sessions = SessionState().apply { update(Session("old-session", "old-access", refreshToken = "old-refresh")) }
    private val client = OkHttpClient.Builder().addInterceptor(SessionInterceptor(base, sessions)).build()
    private val repository = GoogleRepository(client, base)
    @After fun close() { server.shutdown() }
    private val tokens = """{"sessionId":"new-session","accessToken":"new-access","refreshToken":"new-refresh"}"""

    @Test fun googleLoginSendsOnlyIdTokenWithoutExistingAuthorization() = runTest {
        server.enqueue(MockResponse().setBody(tokens))
        val result = repository.login("fixture-id-token") as GoogleLoginResult.SignedIn
        assertEquals("new-session", result.session.owner)
        val request = server.takeRequest()
        assertEquals("/v1/auth/google", request.path); assertNull(request.getHeader("Authorization"))
        val body = JSONObject(request.body.readUtf8())
        assertEquals(setOf("idToken"), body.keys().asSequence().toSet())
        assertEquals("fixture-id-token", body.getString("idToken"))
    }

    @Test fun linkRequiredIsTypedAndDoesNotPublishTokens() = runTest {
        server.enqueue(MockResponse().setResponseCode(409).setBody("""{"code":"LINK_REQUIRED","message":"Confirm","retryable":false,"linkChallengeId":"00000000-0000-4000-8000-000000000401","maskedEmail":"a***@example.com","expiresAt":"2026-12-12T00:00:00+07:00"}"""))
        val result = repository.login("fixture-id-token") as GoogleLoginResult.LinkRequired
        assertEquals("a***@example.com", result.maskedEmail)
        assertEquals("old-session", sessions.value?.owner)
    }

    @Test fun wrongLinkPasswordDoesNotRefreshOrLogoutExistingSession() = runTest {
        server.enqueue(MockResponse().setResponseCode(401).setBody("""{"code":"INVALID_CREDENTIALS","message":"Mật khẩu không đúng.","retryable":false}"""))
        try { repository.link("00000000-0000-4000-8000-000000000401", "WrongPassword1"); fail("Expected rejection") }
        catch (e: ApiException) { assertEquals(401, e.status) }
        assertEquals(1, server.requestCount); assertEquals("old-session", sessions.value?.owner)
        val request = server.takeRequest()
        assertNull(request.getHeader("Authorization"))
        val body = JSONObject(request.body.readUtf8())
        assertEquals(setOf("linkChallengeId", "password"), body.keys().asSequence().toSet())
    }
}
