package vn.group10.photos.feature.auth

import java.util.concurrent.TimeUnit
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.MockResponse
import okhttp3.mockwebserver.MockWebServer
import okhttp3.mockwebserver.SocketPolicy
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.MainDispatcherRule
import vn.group10.photos.core.ApiTransport
import vn.group10.photos.core.Session
import vn.group10.photos.core.SessionState
import vn.group10.photos.example

class AccountViewModelTest {
    @get:Rule val main = MainDispatcherRule()
    private val server = MockWebServer().apply { start() }
    private val client = OkHttpClient.Builder().retryOnConnectionFailure(false)
        .readTimeout(2, TimeUnit.SECONDS).build()
    private val state = SessionState().apply { update(Session("A", "test-a")) }
    private val repo = AuthRepository(ApiTransport(client, server.url("/v1/"), null))
    private val vm = AccountViewModel(repo, state)

    @After fun close() {
        server.shutdown()
        client.connectionPool.evictAll()
        client.dispatcher.executorService.shutdown()
    }

    private suspend fun idle() = withContext(Dispatchers.Default) {
        withTimeout(5_000) { while (vm.busy) delay(10) }
    }

    private suspend fun loaded() = withContext(Dispatchers.Default) {
        withTimeout(5_000) { while (vm.state.loading) delay(10) }
    }

    private fun enqueueAccount() {
        server.enqueue(MockResponse().setBody(example("auth/me.success")))
    }

    private fun enqueueQuota() {
        server.enqueue(MockResponse().setBody(
            """{"usedBytes":5242880,"reservedBytes":2097152,"limitBytes":10485760,"availableBytes":3145728}"""
        ))
    }

    @Test fun loadReadsProfileAndActualQuota() = runBlocking {
        enqueueAccount(); enqueueQuota()
        vm.load(); loaded()
        assertEquals("Demo A", vm.state.name)
        assertEquals("demo.a@example.com", vm.state.email)
        assertEquals(5242880L, vm.state.quota?.usedBytes)
        assertEquals(3145728L, vm.state.quota?.availableBytes)
        assertEquals("/v1/me", server.takeRequest().path)
        assertEquals("/v1/me/quota", server.takeRequest().path)
    }

    @Test fun failedQuotaRefreshKeepsThePreviousNumbers() = runBlocking {
        enqueueAccount(); enqueueQuota()
        vm.load(); loaded()
        val previous = vm.state.quota
        enqueueAccount()
        server.enqueue(MockResponse().setResponseCode(503)
            .setBody("""{"code":"DATABASE_UNAVAILABLE","message":"Tạm thời mất kết nối.","retryable":true}"""))
        vm.load(); loaded()
        assertEquals(previous, vm.state.quota)
        assertTrue(vm.state.quotaError.isNotBlank())
        assertEquals("", vm.state.error)
    }

    @Test fun failedProfileDoesNotPreventQuotaLoading() = runBlocking {
        server.enqueue(MockResponse().setResponseCode(503)
            .setBody("""{"code":"DATABASE_UNAVAILABLE","message":"Tạm thời mất kết nối.","retryable":true}"""))
        enqueueQuota()
        vm.load(); loaded()
        assertTrue(vm.state.error.isNotBlank())
        assertEquals(5242880L, vm.state.quota?.usedBytes)
        assertEquals("", vm.state.quotaError)
    }

    @Test fun repeatedLoadWhileWaitingSendsOnePairOfRequests() = runBlocking {
        server.enqueue(MockResponse().setBody(example("auth/me.success")).setBodyDelay(200, TimeUnit.MILLISECONDS))
        enqueueQuota()
        vm.load(); vm.load(); loaded()
        assertEquals(2, server.requestCount)
    }

    @Test fun lateProfileFromADoesNotLoadQuotaForB() = runBlocking {
        server.enqueue(MockResponse().setBody(example("auth/me.success")).setBodyDelay(200, TimeUnit.MILLISECONDS))
        vm.load()
        assertNotNull(server.takeRequest(3, TimeUnit.SECONDS))
        state.update(Session("B", "test-b"))
        loaded()
        assertEquals("", vm.state.name)
        assertNull(vm.state.quota)
        assertEquals(1, server.requestCount)
    }

    @Test fun logoutClearsTheCurrentSession() = runBlocking {
        server.enqueue(MockResponse().setBody(example("auth/logout.success")))
        vm.logout()
        idle()
        assertNull(state.value)
        assertEquals("/v1/auth/logout", server.takeRequest().path)
    }

    @Test fun logoutWorksLocallyWhenTheNetworkIsLost() = runBlocking {
        server.enqueue(MockResponse().setSocketPolicy(SocketPolicy.DISCONNECT_AFTER_REQUEST))
        vm.logout()
        idle()
        assertNull(state.value)
        assertFalse(vm.busy)
    }

    @Test fun repeatedLogoutWhileBusySendsOneRequest() = runBlocking {
        server.enqueue(MockResponse().setBody(example("auth/logout.success")).setBodyDelay(200, TimeUnit.MILLISECONDS))
        vm.logout()
        vm.logout()
        idle()
        assertEquals(1, server.requestCount)
        assertNull(state.value)
    }

    @Test fun lateLogoutFromADoesNotClearB() = runBlocking {
        server.enqueue(MockResponse().setBody(example("auth/logout.success")).setBodyDelay(300, TimeUnit.MILLISECONDS))
        vm.logout()
        assertNotNull(server.takeRequest(3, TimeUnit.SECONDS))
        state.update(Session("B", "test-b"))
        vm.logout()
        idle()
        assertEquals("B", state.value?.owner)
        assertEquals(1, server.requestCount)
    }
}
