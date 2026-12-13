package vn.group10.photos.feature.assistant

import androidx.lifecycle.ViewModelProvider
import java.util.concurrent.TimeUnit
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.runBlocking
import kotlinx.coroutines.withContext
import kotlinx.coroutines.withTimeout
import okhttp3.OkHttpClient
import okhttp3.mockwebserver.*
import org.json.JSONObject
import org.junit.*
import org.junit.Assert.*
import vn.group10.photos.MainDispatcherRule
import vn.group10.photos.core.*
import vn.group10.photos.example
import vn.group10.photos.exampleJson

class AssistantViewModelTest {
    @get:Rule val main = MainDispatcherRule()
    private val server = MockWebServer().apply { start() }
    private val client = OkHttpClient.Builder().retryOnConnectionFailure(false).readTimeout(2, TimeUnit.SECONDS).build()
    private val repo = AssistantRepository(ApiTransport(client, server.url("/v1/"), null))
    private val vm = AssistantViewModel(repo)
    @After fun close() { server.shutdown(); client.connectionPool.evictAll(); Network.update(null) }
    private suspend fun idle(model: AssistantViewModel = vm) = withContext(Dispatchers.Default) {
        withTimeout(8_000) { while (model.busy) delay(10) }
    }
    private fun replyWithProposal(): String = exampleJson("assistant/sendMessage.success").apply {
        put("proposal", exampleJson("assistant/getProposal.success"))
        getJSONObject("reply").put("kind", "PROPOSAL").put("content", "Kiểm tra đề xuất trước khi xác nhận.")
    }.toString()
    private suspend fun prepare(model: AssistantViewModel = vm) {
        server.enqueue(MockResponse().setBody(example("assistant/createConversation.success")))
        server.enqueue(MockResponse().setBody(replyWithProposal()))
        model.input = "Tạo album Biển từ các ảnh này"; model.send(); idle(model)
        assertNotNull(model.proposal); server.takeRequest(); server.takeRequest()
    }

    @Test fun completedChatFailureOffersNewAttemptAndRetainsDraft() = runBlocking {
        prepare()
        val draft = vm.proposal!!
        vm.editName("Tên đang soạn")
        val failure = exampleJson("assistant/sendMessage.success").apply {
            getJSONObject("reply").put("kind", "ERROR").put("content", "LLM_TIMEOUT: Tạm thời quá giờ")
            getJSONObject("state").put("pendingProposalId", draft.id)
            put("proposal", JSONObject.NULL)
            put("recovery", JSONObject().put("code", "LLM_TIMEOUT").put("retryable", true).put("action", "RETRY_TURN"))
        }
        server.enqueue(MockResponse().setBody(failure.toString()))
        vm.input = "Chỉ lấy ảnh năm 2026"; vm.send(); idle()
        val first = JSONObject(server.takeRequest().body.readUtf8())
        assertTrue(vm.canRetryTurn)
        assertNull(vm.pending)
        assertEquals(draft.id, vm.proposal?.id)
        assertEquals("Tên đang soạn", vm.draftName)
        server.enqueue(MockResponse().setBody(example("assistant/sendMessage.success")))
        vm.retryTurn(); idle()
        val second = JSONObject(server.takeRequest().body.readUtf8())
        assertNotEquals(first.getString("requestId"), second.getString("requestId"))
        assertEquals(first.getString("text"), second.getString("text"))
        assertFalse(vm.canRetryTurn)
    }

    @Test fun currentPhotoSelectionAndSuggestionsAreUsedByNextMessage() = runBlocking {
        server.enqueue(MockResponse().setBody(example("assistant/createConversation.success")))
        val reply = exampleJson("assistant/sendMessage.success").apply {
            put("suggestedMessages", org.json.JSONArray(listOf("Tạo album từ các ảnh đã chọn", "Hoàn tác")))
        }
        server.enqueue(MockResponse().setBody(reply.toString()))
        vm.input = "Tìm ảnh biển"; vm.send(); idle()
        server.takeRequest(); server.takeRequest()
        assertEquals(2, vm.suggestedMessages.size)
        val photo = "11111111-1111-4111-8111-111111111111"
        vm.select(photo)
        server.enqueue(MockResponse().setBody(example("assistant/sendMessage.success")))
        vm.input = "Tạo album từ ảnh đã chọn"; vm.send(); idle()
        val sent = JSONObject(server.takeRequest().body.readUtf8())
        assertTrue((0 until sent.getJSONArray("selectedPhotoIds").length()).any {
            sent.getJSONArray("selectedPhotoIds").getString(it) == photo
        })
    }

    @Test fun lostMessageResponseRecoversOriginalTurnWithoutDuplicatingBubbles() = runBlocking {
        server.enqueue(MockResponse().setBody(example("assistant/createConversation.success")))
        server.enqueue(MockResponse().setSocketPolicy(SocketPolicy.DISCONNECT_AFTER_REQUEST))
        server.enqueue(MockResponse().setBody("""{"status":"SUCCEEDED"}"""))
        server.enqueue(MockResponse().setBody(example("assistant/sendMessage.success")))
        vm.input = "Tìm ảnh biển"; vm.send(); idle()
        assertNull(vm.pending); assertEquals(2, vm.bubbles.size)
        server.takeRequest()
        val first = server.takeRequest()
        val lookup = server.takeRequest()
        val replay = server.takeRequest()
        val body = first.body.readUtf8()
        assertEquals("/v1/requests/" + JSONObject(body).getString("requestId"), lookup.path)
        assertEquals("GET", lookup.method)
        assertEquals(body, replay.body.readUtf8())
        assertEquals(4, server.requestCount)
    }

    @Test fun newConversationResetsUiAndCreatesOnlyOnItsFirstMessage() = runBlocking<Unit> {
        server.enqueue(MockResponse().setBody(example("assistant/createConversation.success")))
        server.enqueue(MockResponse().setBody(example("assistant/sendMessage.success")))
        vm.input = "Tìm ảnh biển"; vm.send(); idle()
        val firstId = JSONObject(server.takeRequest().body.readUtf8()).getString("requestId")
        server.takeRequest()
        vm.newConversation()
        assertNull(vm.conversationId); assertTrue(vm.bubbles.isEmpty()); assertEquals("", vm.input)
        assertNull(vm.card); assertNull(vm.proposal); assertNull(vm.execution)
        assertEquals(2, server.requestCount)
        server.enqueue(MockResponse().setBody(example("assistant/createConversation.success")))
        server.enqueue(MockResponse().setBody(example("assistant/sendMessage.success")))
        vm.input = "Tìm ảnh có thác nước"; vm.send(); idle()
        val secondId = JSONObject(server.takeRequest().body.readUtf8()).getString("requestId")
        assertNotEquals(firstId, secondId)
        server.takeRequest()
    }

    @Test fun lostConversationResponseReusesCreationIdBeforeSendingMessage() = runBlocking {
        server.enqueue(MockResponse().setSocketPolicy(SocketPolicy.DISCONNECT_AFTER_REQUEST))
        server.enqueue(MockResponse().setBody(example("assistant/createConversation.success")))
        server.enqueue(MockResponse().setBody(example("assistant/sendMessage.success")))
        vm.input = "Tìm ảnh biển"; vm.send(); idle()
        assertNull(vm.conversationId); assertNotNull(vm.pending)
        vm.resend(); idle()
        assertNotNull(vm.conversationId); assertEquals(2, vm.bubbles.size)
        val first = server.takeRequest(); val replay = server.takeRequest(); val message = server.takeRequest()
        assertEquals("/v1/conversations", first.path); assertEquals(first.path, replay.path)
        assertEquals(first.body.readUtf8(), replay.body.readUtf8())
        assertTrue(message.path!!.endsWith("/messages"))
    }

    @Test fun clearingAConditionSendsNullRatherThanKeepingItsPreviousValue() {
        val patch = criteriaPatch(vn.group10.photos.feature.search.Conditions(ocr = "biển"))
        assertEquals("biển", patch.getString("ocrKeyword"))
        assertTrue(patch.isNull("provinceCode")); assertTrue(patch.isNull("dateFrom"))
    }

    @Test fun confirmRecoverySurvivesAnotherLostStatusResponse() = runBlocking {
        prepare()
        server.enqueue(MockResponse().setSocketPolicy(SocketPolicy.DISCONNECT_AFTER_REQUEST))
        server.enqueue(MockResponse().setResponseCode(503).setBody(example("auth/unavailable.error")))
        vm.confirm(); idle()
        val id = vm.pending!!.requestId
        val originalBody = vm.pending!!.body
        assertEquals(ActionKind.CONFIRM, vm.pending!!.kind)
        server.enqueue(MockResponse().setResponseCode(404).setBody(example("auth/notfound.error")))
        server.enqueue(MockResponse().setBody(exampleJson("assistant/confirmProposal.success").put("requestId", id).toString()))
        vm.resend(); idle()
        assertNull(vm.pending); assertEquals(id, vm.execution!!.requestId)
        val original = server.takeRequest(); val firstLookup = server.takeRequest()
        val secondLookup = server.takeRequest(); val replay = server.takeRequest()
        assertEquals(originalBody, original.body.readUtf8()); assertEquals(originalBody, replay.body.readUtf8())
        assertEquals("/v1/requests/$id", firstLookup.path); assertEquals(firstLookup.path, secondLookup.path)
    }

    @Test fun partialExecutionRetriesOriginalConfirmId() = runBlocking {
        prepare()
        val partial = exampleJson("assistant/confirmProposal.success").apply {
            put("status", "PARTIAL")
            getJSONArray("items").getJSONObject(0).put("status", "FAILED").put("canRetry", true)
                .put("error", JSONObject().put("code", "TEMPORARY").put("message", "Tạm thời chưa thêm được ảnh").put("retryable", true))
        }
        server.dispatcher = object : Dispatcher() {
            override fun dispatch(request: RecordedRequest): MockResponse {
                val id = JSONObject(request.body.clone().readUtf8()).getString("requestId")
                val response = if (request.path!!.endsWith("/confirm")) JSONObject(partial.toString())
                    else exampleJson("assistant/retryProposalExecution.success")
                return MockResponse().setBody(response.put("requestId", id).toString())
            }
        }
        vm.confirm(); idle()
        val originalId = vm.execution!!.requestId
        assertEquals(originalId, JSONObject(server.takeRequest().body.readUtf8()).getString("requestId"))
        vm.retryExecution(); idle()
        val retry = server.takeRequest()
        assertEquals("/v1/assistant/requests/$originalId/retry", retry.path)
        assertEquals(originalId, JSONObject(retry.body.readUtf8()).getString("requestId"))
    }

    @Test fun interruptedRunCanBeResumedWithOriginalId() = runBlocking<Unit> {
        prepare()
        val running = exampleJson("assistant/confirmProposal.success").put("status", "RUNNING")
        server.dispatcher = object : Dispatcher() {
            override fun dispatch(request: RecordedRequest): MockResponse = MockResponse().setBody(
                if (request.path!!.endsWith("/retry")) exampleJson("assistant/retryProposalExecution.success").toString()
                else running.toString())
        }
        vm.confirm(); idle()
        repeat(4) { vm.pollExecution() }
        assertFalse(vm.executionStalled)
        vm.pollExecution()
        assertTrue(vm.executionStalled)
        val originalId = vm.execution!!.requestId
        while (server.takeRequest(0, java.util.concurrent.TimeUnit.MILLISECONDS) != null) { /* drop earlier requests */ }
        vm.retryExecution(); idle()
        assertEquals("/v1/assistant/requests/$originalId/retry", server.takeRequest().path)
        assertFalse(vm.executionStalled)
    }

    @Test fun accountSwitchCreatesNewViewModelsWhileRefreshKeepsThem() = runBlocking {
        val models = SessionModels()
        Network.update(Session("A", "a"))
        val ownerA = models.owner(Network.session.value!!.scope.toString())
        val a = ViewModelProvider(ownerA, modelFactory { AssistantViewModel(repo) })[AssistantViewModel::class.java]
        prepare(a)
        server.enqueue(MockResponse().setSocketPolicy(SocketPolicy.DISCONNECT_AFTER_REQUEST))
        server.enqueue(MockResponse().setResponseCode(503).setBody("""{"code":"OFFLINE","message":"Tạm ngắt kết nối.","retryable":true}"""))
        a.input = "Ảnh riêng của A"; a.send(); idle(a)
        assertNotNull(a.conversationId); assertNotNull(a.pending); assertTrue(a.bubbles.isNotEmpty())
        Network.update(Session("A", "refreshed"))
        assertSame(ownerA, models.owner(Network.session.value!!.scope.toString()))
        Network.update(Session("B", "b"))
        val ownerB = models.owner(Network.session.value!!.scope.toString())
        val b = ViewModelProvider(ownerB, modelFactory { AssistantViewModel(repo) })[AssistantViewModel::class.java]
        assertNotSame(a, b); assertEquals("", b.input)
        assertNull(b.conversationId); assertNull(b.pending); assertTrue(b.bubbles.isEmpty())
        ownerB.viewModelStore.clear()
    }
}
