package vn.group10.photos.feature.assistant

import java.util.concurrent.TimeUnit
import kotlinx.coroutines.runBlocking
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.*
import org.junit.After
import org.junit.Assert.*
import org.junit.Test
import vn.group10.photos.core.*
import vn.group10.photos.example
import vn.group10.photos.exampleJson

class AssistantRepositoryTest {
    private val server = MockWebServer().apply { start() }
    private val client = OkHttpClient.Builder().retryOnConnectionFailure(false).readTimeout(500, TimeUnit.MILLISECONDS).build()
    private val repo = AssistantRepository(ApiTransport(client, server.url("/v1/"), null))
    @After fun close() { server.shutdown(); client.connectionPool.evictAll() }
    private fun confirm(): AssistantAction = AssistantAction(ActionKind.CONFIRM,
        "proposals/00000000-0000-4000-8000-000000000007/confirm", "POST", example("assistant/confirmProposal.request"))

    @Test fun confirmTimeoutLooksUpOriginalRequestBeforeAnyReplay() = runBlocking {
        server.enqueue(MockResponse().setSocketPolicy(SocketPolicy.NO_RESPONSE))
        server.enqueue(MockResponse().setBody(example("auth/request-status.success")))
        val action = confirm()
        val result = repo.execute(action)
        assertEquals("SUCCEEDED", result.getString("status"))
        val first = server.takeRequest(); val lookup = server.takeRequest()
        assertEquals("/v1/${action.path}", first.path)
        assertEquals("/v1/requests/${action.requestId}", lookup.path)
        assertEquals("GET", lookup.method); assertEquals(2, server.requestCount)
    }

    @Test fun missingConfirmRequestReplaysSameBodyAndId() = runBlocking {
        server.enqueue(MockResponse().setSocketPolicy(SocketPolicy.DISCONNECT_AFTER_REQUEST))
        server.enqueue(MockResponse().setResponseCode(404).setBody(example("auth/notfound.error")))
        server.enqueue(MockResponse().setBody(example("assistant/confirmProposal.success")))
        val action = confirm()
        repo.execute(action)
        val first = server.takeRequest(); val lookup = server.takeRequest(); val replay = server.takeRequest()
        assertEquals("/v1/requests/${action.requestId}", lookup.path)
        assertEquals(first.path, replay.path)
        assertEquals(first.body.readUtf8(), replay.body.readUtf8())
    }

    @Test fun lostRetryResponseReadsStatusUsingOriginalExecutionId() = runBlocking {
        val id = exampleJson("assistant/retryProposalExecution.request").getString("requestId")
        server.enqueue(MockResponse().setSocketPolicy(SocketPolicy.DISCONNECT_AFTER_REQUEST))
        server.enqueue(MockResponse().setBody(example("assistant/retryProposalExecution.success")))
        val result = repo.execute(AssistantAction(ActionKind.RETRY, "assistant/requests/$id/retry", "POST", requestBody(id).toString()))
        assertEquals("SUCCEEDED", result.getString("status"))
        assertEquals("/v1/assistant/requests/$id/retry", server.takeRequest().path)
        assertEquals("/v1/requests/$id", server.takeRequest().path)
        assertEquals(2, server.requestCount)
    }

    @Test fun proposalEditsUseExpectedVersionAndConditionsUseTheirOwnEndpoint() = runBlocking {
        server.enqueue(MockResponse().setBody(example("assistant/editProposal.success")))
        server.enqueue(MockResponse().setBody(example("assistant/submitConditions.success")))
        val editBody = example("assistant/editProposal.request")
        val edited = repo.execute(AssistantAction(ActionKind.EDIT, "proposals/proposal", "PATCH", editBody))
        assertEquals(2, AssistantRepository.decodeProposal(edited).version)
        val edit = server.takeRequest()
        assertEquals("PATCH", edit.method)
        assertEquals(exampleJson("assistant/editProposal.request").getInt("expectedVersion"), org.json.JSONObject(edit.body.readUtf8()).getInt("expectedVersion"))
        repo.execute(AssistantAction(ActionKind.CONDITIONS, "conversations/conversation/conditions", "POST", example("assistant/submitConditions.request")))
        assertEquals("/v1/conversations/conversation/conditions", server.takeRequest().path)
    }
}
