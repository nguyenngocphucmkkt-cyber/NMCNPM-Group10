package vn.group10.photos.feature.auth

import kotlinx.coroutines.runBlocking
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.*
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.*
import org.junit.Test
import vn.group10.photos.core.*
import vn.group10.photos.example

class AuthRepositoryTest {
    private val server = MockWebServer().apply { start() }
    private val repo = AuthRepository(ApiTransport(OkHttpClient(), server.url("/v1/"), null))
    @After fun close() { server.shutdown() }
    @Test fun loginSendsOnlyEmailAndPassword() = runBlocking {
        server.enqueue(MockResponse().setBody(example("auth/login.success")))
        val result = repo.login(" a@example.com ", "  ExamplePassword1  ")
        val request = server.takeRequest()
        assertEquals("/v1/auth/login", request.path)
        val body = JSONObject(request.body.readUtf8())
        assertEquals(setOf("email", "password"), body.keys().asSequence().toSet())
        assertEquals("a@example.com", body.getString("email"))
        assertEquals("  ExamplePassword1  ", body.getString("password"))
        assertTrue(result.refreshToken.isNotBlank())
    }
}
