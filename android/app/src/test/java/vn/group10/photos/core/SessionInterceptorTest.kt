package vn.group10.photos.core

import java.util.concurrent.CountDownLatch
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicInteger
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.runBlocking
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.mockwebserver.*
import org.junit.After
import org.junit.Assert.*
import org.junit.Test
import vn.group10.photos.example

class SessionInterceptorTest {
    private val server = MockWebServer().apply { start() }
    private val state = SessionState()
    private val client = OkHttpClient.Builder().retryOnConnectionFailure(false)
        .addInterceptor(SessionInterceptor(server.url("/v1/"), state)).build()
    @After fun close() { server.shutdown(); client.dispatcher.executorService.shutdown(); client.connectionPool.evictAll() }

    @Test fun parallelUnauthorizedRequestsRefreshOnlyOnce() = runBlocking {
        state.update(Session("A", "old", refreshToken = "rotating"))
        val scope = state.value!!.scope
        val both = CountDownLatch(2)
        val refreshes = AtomicInteger()
        val renewed = vn.group10.photos.exampleJson("auth/refresh.success").getString("accessToken")
        server.dispatcher = object : Dispatcher() {
            override fun dispatch(request: RecordedRequest): MockResponse = when {
                request.path == "/v1/auth/refresh" -> {
                    refreshes.incrementAndGet()
                    assertEquals("rotating", org.json.JSONObject(request.body.readUtf8()).getString("refreshToken"))
                    MockResponse().setBody(example("auth/refresh.success"))
                }
                request.getHeader("Authorization") == "Bearer old" -> {
                    both.countDown(); assertTrue(both.await(5, TimeUnit.SECONDS))
                    MockResponse().setResponseCode(401).setBody(example("auth/unauthorized.error"))
                }
                else -> { assertEquals("Bearer $renewed", request.getHeader("Authorization")); MockResponse().setBody("{}") }
            }
        }
        (1..2).map { async(Dispatchers.IO) { client.newCall(Request.Builder().url(server.url("/v1/photos")).build()).execute().use { it.code } } }
            .awaitAll().forEach { assertEquals(200, it) }
        assertEquals(1, refreshes.get())
        assertEquals(scope, state.value!!.scope)
    }

    @Test fun signedUrlOnAnotherHostGetsNeitherAuthorizationNorNgrokHeader() {
        state.update(Session("A", "private"))
        // Cổng khác cũng là nguồn khác; tên host của MockWebServer thay đổi theo máy nên không dùng để phân biệt.
        val storage = MockWebServer().apply { start(); enqueue(MockResponse().setBody("image")) }
        val storageUrl = storage.url("/signed/image")
        client.newCall(Request.Builder().url(storageUrl).header("Authorization", "Bearer should-be-removed")
            .header("ngrok-skip-browser-warning", "true").build()).execute().close()
        val recorded = storage.takeRequest()
        storage.shutdown()
        assertNull(recorded.getHeader("Authorization")); assertNull(recorded.getHeader("ngrok-skip-browser-warning"))
    }

    @Test fun refreshFailureClearsSessionAndDoesNotRetryOriginal() {
        state.update(Session("A", "old", refreshToken = "invalid"))
        server.enqueue(MockResponse().setResponseCode(401).setBody(example("auth/unauthorized.error")))
        server.enqueue(MockResponse().setResponseCode(401).setBody(example("auth/refresh-reused.error")))
        client.newCall(Request.Builder().url(server.url("/v1/photos")).build()).execute().use {
            assertEquals(401, it.code); assertTrue(it.body!!.string().isNotEmpty())
        }
        assertNull(state.value); assertEquals(2, server.requestCount)
    }

    @Test fun busyServerDuringRefreshKeepsSession() {
        state.update(Session("A", "old", refreshToken = "refresh"))
        server.enqueue(MockResponse().setResponseCode(401))
        server.enqueue(MockResponse().setResponseCode(503))
        try {
            client.newCall(Request.Builder().url(server.url("/v1/photos")).build()).execute()
            fail("A failed refresh must surface as a retryable connection error")
        } catch (_: java.io.IOException) { assertEquals("refresh", state.value!!.refreshToken) }
    }

    @Test fun second401IsNotRefreshedAgain() {
        state.update(Session("A", "old", refreshToken = "refresh"))
        server.enqueue(MockResponse().setResponseCode(401))
        server.enqueue(MockResponse().setBody(example("auth/refresh.success")))
        server.enqueue(MockResponse().setResponseCode(401))
        client.newCall(Request.Builder().url(server.url("/v1/photos")).build()).execute().use { assertEquals(401, it.code) }
        assertEquals(3, server.requestCount); assertNull(state.value)
    }

    @Test fun requestBoundToOldAccountCannotUseNewToken() {
        state.update(Session("A", "a")); val scope = state.value!!.scope
        state.update(Session("B", "b"))
        try {
            client.newCall(Request.Builder().url(server.url("/v1/photos")).tag(SessionScope::class.java, SessionScope(scope)).build()).execute()
            fail("Old account request must be rejected")
        } catch (_: java.io.IOException) { assertEquals(0, server.requestCount) }
    }
}
