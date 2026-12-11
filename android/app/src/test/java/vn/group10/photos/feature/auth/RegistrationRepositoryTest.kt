package vn.group10.photos.feature.auth

import kotlinx.coroutines.runBlocking
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import org.json.JSONObject
import org.junit.After
import org.junit.Assert.*
import org.junit.Test
import vn.group10.photos.core.ApiTransport
import vn.group10.photos.example

class RegistrationRepositoryTest {
    private val server = MockWebServer().apply { start() }
    private val repo = RegistrationRepository(ApiTransport(OkHttpClient(), server.url("/v1/"), null))
    @After fun close() { server.shutdown() }

    @Test fun startAndResendReadChallengeWithoutCreatingSession() = runBlocking {
        server.enqueue(MockResponse().setBody(example("auth/register.challenge")))
        val result = repo.start(RegistrationForm("Tên", "new@example.com", "ExamplePassword1", "ExamplePassword1"), "request-id")
        val sent = server.takeRequest()
        assertEquals("/v1/auth/register", sent.path)
        val body = JSONObject(sent.body.readUtf8())
        assertEquals(setOf("requestId", "displayName", "email", "password", "passwordConfirmation"), body.keys().asSequence().toSet())
        assertTrue(result.resendAt < result.expiresAt)
        server.enqueue(MockResponse().setBody(example("auth/register.challenge")))
        assertEquals(result, repo.resend(result.id, "resend-id"))
        val resend = server.takeRequest()
        assertEquals("/v1/auth/register/resend", resend.path)
        assertEquals(setOf("challengeId", "requestId"), JSONObject(resend.body.readUtf8()).keys().asSequence().toSet())
    }

    @Test fun verificationSendsOnlyCodeAndChallenge() = runBlocking {
        server.enqueue(MockResponse().setBody(example("auth/register.complete")))
        repo.verify("challenge-id", "012345")
        val request = server.takeRequest()
        assertEquals("/v1/auth/register/verify", request.path)
        val body = JSONObject(request.body.readUtf8())
        assertEquals(setOf("challengeId", "code"), body.keys().asSequence().toSet())
        assertEquals("012345", body.getString("code"))
    }
}
