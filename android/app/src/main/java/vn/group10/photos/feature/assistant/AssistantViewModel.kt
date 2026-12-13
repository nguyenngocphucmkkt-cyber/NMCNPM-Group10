package vn.group10.photos.feature.assistant

import androidx.compose.runtime.*
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import vn.group10.photos.core.*
import vn.group10.photos.feature.search.Conditions

data class ChatBubble(val user: Boolean, val text: String, val photos: List<String> = emptyList(),
    val unavailable: Set<String> = emptySet(), val partial: Boolean = false)

class AssistantViewModel(private val repo: AssistantRepository = AssistantRepository()) : ViewModel() {
    var conversationId by mutableStateOf<String?>(null); private set
    var bubbles by mutableStateOf<List<ChatBubble>>(emptyList()); private set
    var input by mutableStateOf("")
    var busy by mutableStateOf(false); private set
    var error by mutableStateOf(""); private set
    var pending by mutableStateOf<AssistantAction?>(null); private set
    var proposal by mutableStateOf<Proposal?>(null); private set
    var execution by mutableStateOf<Execution?>(null); private set
    private var runningPolls by mutableIntStateOf(0)
    /** The server may have stopped mid-run; retrying a live run is safe because it waits for the same lock. */
    val executionStalled get() = execution?.status == "RUNNING" && runningPolls >= 5
    var card by mutableStateOf<JSONObject?>(null); private set
    var criteria by mutableStateOf(Conditions())
    var task by mutableStateOf("SEARCH"); private set
    var albumName by mutableStateOf("")
    var selected by mutableStateOf<Set<String>>(emptySet()); private set
    var focusPhotos by mutableStateOf<List<String>>(emptyList()); private set
    var selectedAlbum by mutableStateOf("")
    var draftName by mutableStateOf(""); private set
    var draftPhotos by mutableStateOf<List<String>>(emptyList()); private set
    var partialConsent by mutableStateOf(false); private set
    var suggestedMessages by mutableStateOf<List<String>>(emptyList()); private set
    var canRetryTurn by mutableStateOf(false); private set
    var activeFilterSummary by mutableStateOf(""); private set
    val proposalDirty get() = proposal?.let { it.name != draftName.trim() || it.photos != draftPhotos } == true
    private var createId = newRequestId()
    private var uncertain = false
    private var lastTurn: AssistantAction? = null
    private var pendingText = ""

    fun newConversation() {
        if (busy || pending != null || execution?.status == "RUNNING") return
        conversationId = null
        bubbles = emptyList()
        input = ""; error = ""
        card = null; criteria = Conditions(); task = "SEARCH"
        albumName = ""; selected = emptySet(); selectedAlbum = ""
        focusPhotos = emptyList()
        showProposal(null); execution = null; partialConsent = false
        suggestedMessages = emptyList(); canRetryTurn = false; activeFilterSummary = ""
        createId = newRequestId(); uncertain = false; lastTurn = null; pendingText = ""
    }

    private fun launch(action: suspend () -> Unit) {
        if (busy) return
        busy = true; error = ""
        viewModelScope.launch {
            try { action() }
            catch (e: CancellationException) { throw e }
            catch (e: Exception) {
                error = e.userMessage()
                uncertain = true
                if (e is ApiException && !e.retryable) { pending = null; uncertain = false }
            } finally { busy = false }
        }
    }

    fun send() {
        if (busy || pending != null || execution?.status == "RUNNING" || input.isBlank()) return
        if (input.length > 8000) { error = "Tin nhắn quá dài. Hãy giới hạn trong 8.000 ký tự."; return }
        pendingText = input.trim()
        // Build the action before starting I/O so a lost create response also reuses its ID.
        val body = requestBody().put("text", pendingText).put("selectedPhotoIds", JSONArray(selected.toList()))
        if (selectedAlbum.isNotBlank()) body.put("selectedAlbumId", selectedAlbum)
        pending = AssistantAction(ActionKind.MESSAGE, "", "POST", body.toString())
        bubbles = bubbles + ChatBubble(true, pendingText)
        input = ""
        resend()
    }
    fun resend() = launch {
        var action = pending ?: return@launch
        if (action.kind == ActionKind.MESSAGE && action.path.isEmpty()) {
            if (conversationId == null) conversationId = repo.create(createId)
            action = action.copy(path = "conversations/$conversationId/messages")
            pending = action
            uncertain = false  // The chat POST starts only after conversation creation succeeds.
        }
        val json = repo.execute(action, uncertain)
        accept(action, json)
        pending = null; uncertain = false
    }
    private fun submit(action: AssistantAction) {
        if (busy || pending != null) return
        pending = action; uncertain = false; resend()
    }
    private fun accept(action: AssistantAction, json: JSONObject) {
        when (action.kind) {
            ActionKind.MESSAGE, ActionKind.CONDITIONS -> {
                val reply = json.getJSONObject("reply")
                val content = reply.getString("content")
                partialConsent = content.contains("PARTIAL_RESULTS_CONSENT_REQUIRED") || content.contains("PARTIAL_CONSENT_REQUIRED")
                val photos = json.strings("photoIds")
                val unavailable = json.strings("unavailablePhotoIds").toSet()
                val text = friendlyReply(content, reply.getString("kind"))
                val state = json.getJSONObject("state")
                val recovery = json.optJSONObject("recovery")
                canRetryTurn = recovery?.optBoolean("retryable", false) == true && recovery.optString("action") == "RETRY_TURN"
                suggestedMessages = json.strings("suggestedMessages").take(4)
                criteria = state.optJSONObject("criteria")?.let { decodeCriteria(it) } ?: Conditions()
                activeFilterSummary = listOfNotNull(
                    criteria.description.takeIf { it.isNotBlank() }?.let { "Nội dung: $it" },
                    criteria.ocr.takeIf { it.isNotBlank() }?.let { "Chữ: $it" },
                    (criteria.from + " – " + criteria.to).takeIf { criteria.from.isNotBlank() || criteria.to.isNotBlank() },
                    "Đang lọc địa điểm".takeIf { criteria.province.isNotBlank() }
                ).joinToString(" · ")
                val nextTask = state.getString("currentTask")
                val nextProposal = json.optJSONObject("proposal")?.let(AssistantRepository::decodeProposal)
                lastTurn = action
                if (action.kind == ActionKind.CONDITIONS) bubbles = bubbles + ChatBubble(true, "Đã bổ sung điều kiện")
                bubbles = bubbles + ChatBubble(false, text, photos, unavailable, json.text("searchStatus") == "PARTIAL")
                input = ""
                card = json.optJSONObject("conditionCard")
                task = nextTask
                card?.optJSONObject("criteria")?.let { criteria = decodeCriteria(it) }
                selected = state.strings("selectedPhotoIds").toSet()
                focusPhotos = state.strings("focusPhotoIds")
                selectedAlbum = state.text("selectedAlbumId")
                if (nextProposal != null || reply.getString("kind") != "ERROR" || state.text("pendingProposalId") != proposal?.id) {
                    showProposal(nextProposal)
                }
                execution = null
            }
            ActionKind.EDIT, ActionKind.CANCEL -> showProposal(AssistantRepository.decodeProposal(json))
            ActionKind.CONFIRM, ActionKind.RETRY -> {
                execution = AssistantRepository.decodeExecution(json)
                proposal = proposal?.copy(status = "CONFIRMED")
            }
        }
    }
    private fun showProposal(value: Proposal?) {
        proposal = value; draftName = value?.name.orEmpty(); draftPhotos = value?.photos.orEmpty()
    }
    fun editName(value: String) { if (!busy && pending == null) draftName = value }
    fun toggleProposalPhoto(id: String) {
        if (busy || pending != null) return
        val source = proposal?.photos.orEmpty()
        draftPhotos = if (id in draftPhotos) draftPhotos - id else source.filter { it == id || it in draftPhotos }
    }
    fun select(id: String) {
        if (id !in selected && selected.size >= 100) { error = "Chọn tối đa 100 ảnh mỗi lần."; return }
        selected = if (id in selected) selected - id else selected + id
    }
    fun saveProposal() {
        val p = proposal ?: return
        submit(AssistantAction(ActionKind.EDIT, "proposals/${p.id}", "PATCH", requestBody()
            .put("expectedVersion", p.version).put("albumName", draftName.trim()).put("photoIds", JSONArray(draftPhotos)).toString()))
    }
    fun cancel() {
        val p = proposal ?: return
        submit(AssistantAction(ActionKind.CANCEL, "proposals/${p.id}/cancel", "POST", requestBody().put("expectedVersion", p.version).toString()))
    }
    fun confirm() {
        val p = proposal ?: return
        if (proposalDirty || p.status != "PENDING") return
        submit(AssistantAction(ActionKind.CONFIRM, "proposals/${p.id}/confirm", "POST", requestBody().put("version", p.version).toString()))
    }
    fun retryExecution() {
        val original = execution?.requestId ?: return
        runningPolls = 0
        submit(AssistantAction(ActionKind.RETRY, "assistant/requests/$original/retry", "POST", requestBody(original).toString()))
    }
    fun refreshProposal() = launch { proposal?.let { showProposal(repo.proposal(it.id)) } }
    fun conditions() {
        val id = conversationId ?: return
        val body = requestBody()
        if (task in setOf("NONE", "SEARCH", "CREATE_ALBUM", "ADD_PHOTOS")) body.put("criteria", criteriaPatch(criteria))
        if (task in setOf("CREATE_ALBUM", "CREATE_EMPTY_ALBUM", "RENAME") && albumName.isNotBlank()) body.put("albumName", albumName.trim())
        if (task !in setOf("NONE", "SEARCH", "CREATE_EMPTY_ALBUM")) {
            body.put("selectedPhotoIds", JSONArray(selected.toList()))
            if (selectedAlbum.isNotBlank()) body.put("selectedAlbumId", selectedAlbum)
        }
        submit(AssistantAction(ActionKind.CONDITIONS, "conversations/$id/conditions", "POST", body.toString()))
    }
    fun consent() {
        val last = lastTurn ?: return
        val body = JSONObject(last.body).put("requestId", newRequestId()).put("acceptPartialResults", true)
        pendingText = JSONObject(last.body).text("text")
        if (last.kind == ActionKind.MESSAGE && !busy && pending == null) bubbles = bubbles + ChatBubble(true, "Đồng ý dùng kết quả một phần")
        partialConsent = false
        submit(last.copy(body = body.toString()))
    }
    fun retryTurn() {
        if (!canRetryTurn || busy || pending != null || execution?.status == "RUNNING") return
        val last = lastTurn ?: return
        if (last.kind !in setOf(ActionKind.MESSAGE, ActionKind.CONDITIONS)) return
        // A completed error is durable under its original ID. An explicit retry is a new chat attempt.
        val body = JSONObject(last.body).put("requestId", newRequestId())
        if (last.kind == ActionKind.MESSAGE) bubbles = bubbles + ChatBubble(true, "Thử lại lượt trước")
        canRetryTurn = false
        submit(last.copy(body = body.toString()))
    }
    suspend fun pollExecution() {
        val old = execution ?: return
        if (busy || old.status != "RUNNING") { runningPolls = 0; return }
        runningPolls++
        try { execution = AssistantRepository.decodeExecution(repo.status(old.requestId)); error = "" }
        catch (e: CancellationException) { throw e }
        catch (e: Exception) { error = e.userMessage() }
    }
}

private fun decodeCriteria(json: JSONObject) = Conditions(json.text("contentText"), json.text("ocrKeyword"), json.text("provinceCode"),
    json.text("dateFrom"), json.text("dateTo"), json.text("timeType") == "CAPTURED")

internal fun criteriaPatch(fields: Conditions): JSONObject = fields.json().apply {
    // Explicit null clears a field retained by the conversation; omission keeps its old value.
    mapOf("contentText" to fields.description, "ocrKeyword" to fields.ocr, "provinceCode" to fields.province,
        "dateFrom" to fields.from, "dateTo" to fields.to).forEach { (key, value) ->
        if (value.isBlank()) put(key, JSONObject.NULL)
    }
}

fun conditionLabel(value: String): String = when (value) {
    "DESCRIPTION", "contentText" -> "Mô tả ảnh"; "ocrKeyword" -> "Chữ trong ảnh"
    "TIME", "dateFrom", "dateTo", "timeType" -> "Thời gian"
    "LOCATION", "provinceCode" -> "Tỉnh/thành"; "NEW_NAME", "albumName" -> "Tên album"
    "PHOTOS", "selectedPhotoIds" -> "Chọn ảnh"; "ALBUM", "selectedAlbumId" -> "Chọn album"
    else -> "Điều kiện cần bổ sung"
}

private fun friendlyReply(content: String, kind: String): String {
    if (kind == "SEARCH_RESULT" && content.startsWith("Kết quả chưa đầy đủ:")) {
        val explanations = content.substringAfter(":").split(",").mapNotNull {
            when (it.trim()) {
                "indexing" -> "Một số ảnh đang được phân tích."
                "contentText" -> "Chưa tìm được theo mô tả ảnh."
                else -> null
            }
        }
        return (listOf("Kết quả hiện có.") + explanations).joinToString(" ")
    }
    if (kind == "CLARIFICATION" && content.startsWith("Cần bổ sung:")) {
        val missing = content.substringAfter("Cần bổ sung:").substringBefore(". Điều kiện").trim()
        return "Cần bổ sung: " + missing.split(",").joinToString(", ") { conditionLabel(it.trim()) } + "."
    }
    return content.replace(Regex("^[A-Z][A-Z_]+:\\s*"), "")
}
