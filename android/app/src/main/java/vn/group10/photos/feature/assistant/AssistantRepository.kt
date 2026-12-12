package vn.group10.photos.feature.assistant

import java.io.IOException
import kotlinx.coroutines.delay
import org.json.JSONObject
import vn.group10.photos.core.*

enum class ActionKind { MESSAGE, CONDITIONS, EDIT, CANCEL, CONFIRM, RETRY }
data class AssistantAction(val kind: ActionKind, val path: String, val method: String, val body: String) {
    val requestId: String get() = JSONObject(body).getString("requestId")
}
data class Proposal(val id: String, val name: String, val photos: List<String>, val version: Int,
    val expiresAt: String, val status: String, val partial: Boolean)
data class ExecutionItem(val position: Int, val photoId: String, val status: String, val error: String, val retryable: Boolean)
data class Execution(val requestId: String, val status: String, val albumId: String, val items: List<ExecutionItem>, val error: String, val retryable: Boolean)

class AssistantRepository(private val api: ApiTransport = ApiTransport()) {
    suspend fun create(id: String): String = api.call("conversations", "POST", requestBody(id)).getString("conversationId")
    suspend fun proposal(id: String): Proposal = decodeProposal(api.call("proposals/$id"))
    suspend fun status(id: String): JSONObject = api.call("requests/$id")

    suspend fun execute(action: AssistantAction, uncertain: Boolean = false): JSONObject {
        val chatTurn = action.kind == ActionKind.MESSAGE || action.kind == ActionKind.CONDITIONS
        if (uncertain && chatTurn) return recoverTurn(action)
        if (action.kind == ActionKind.CONFIRM && uncertain) return recoverConfirm(action)
        if (action.kind == ActionKind.RETRY && uncertain) return status(action.requestId)
        return try { api.call(action.path, action.method, JSONObject(action.body)) }
        catch (e: ApiException) { throw e }
        catch (e: IOException) {
            when (action.kind) {
                ActionKind.MESSAGE, ActionKind.CONDITIONS -> recoverTurn(action)
                ActionKind.CONFIRM -> recoverConfirm(action)
                ActionKind.RETRY -> status(action.requestId)
                else -> throw e
            }
        }
    }

    private suspend fun recoverTurn(action: AssistantAction): JSONObject {
        // The status response has no conversation payload. The original POST can read its
        // cached turn using the identical id and body after the backend commits it.
        for (attempt in 0..2) {
            if (attempt > 0) delay(500L * attempt)
            val snapshot = try { status(action.requestId) }
            catch (e: ApiException) {
                if (e.status != 404) throw e
                null
            } catch (e: IOException) {
                if (attempt == 2) throw e
                continue
            }
            if (snapshot == null || snapshot.text("status") in setOf("SUCCEEDED", "PARTIAL", "FAILED"))
                return api.call(action.path, action.method, JSONObject(action.body))
        }
        throw IOException("Yêu cầu đang được xử lý.")
    }

    private suspend fun recoverConfirm(action: AssistantAction): JSONObject {
        try {
            val result = status(action.requestId)
            val error = result.optJSONObject("error")
            if (error?.text("code") in setOf("PROPOSAL_REVIEW_REQUIRED", "EMPTY_SELECTION")) {
                throw ApiException(error!!.getString("code"), 409, false, error.getString("message"))
            }
            return result
        }
        catch (e: ApiException) { if (e.status != 404) throw e }
        // A missing request can mean the original POST never arrived. Replay its exact body.
        return api.call(action.path, action.method, JSONObject(action.body))
    }

    companion object {
        fun decodeProposal(json: JSONObject) = Proposal(json.getString("proposalId"), json.getString("albumName"),
            json.strings("photoIds"), json.getInt("version"), json.getString("expiresAt"), json.getString("status"), json.getBoolean("basedOnPartialSearch"))
        fun decodeExecution(json: JSONObject): Execution {
            val rows = json.getJSONArray("items")
            return Execution(json.getString("requestId"), json.getString("status"), json.text("resultRef"),
                (0 until rows.length()).map { index -> rows.getJSONObject(index).let { row ->
                    ExecutionItem(row.getInt("position"), row.getString("targetId"), row.getString("status"),
                        row.optJSONObject("error")?.text("message").orEmpty(), row.getBoolean("canRetry"))
                } }, json.optJSONObject("error")?.text("message").orEmpty(), json.optJSONObject("error")?.optBoolean("retryable") == true)
        }
    }
}
