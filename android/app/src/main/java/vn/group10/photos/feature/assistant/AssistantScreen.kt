package vn.group10.photos.feature.assistant

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.lifecycle.viewmodel.compose.viewModel
import org.json.JSONObject
import vn.group10.photos.core.*
import vn.group10.photos.feature.albums.Album
import vn.group10.photos.feature.albums.AlbumsRepository
import vn.group10.photos.feature.search.CriteriaFields
import kotlinx.coroutines.flow.collectLatest

@Composable
fun AssistantScreen(openPhoto: (String) -> Unit, openAlbum: (String) -> Unit) {
    val vm: AssistantViewModel = viewModel()
    var now by remember { mutableLongStateOf(System.currentTimeMillis()) }
    VisiblePolling { now = System.currentTimeMillis(); vm.pollExecution() }
    val list = rememberLazyListState()
    val keyboard = LocalSoftwareKeyboardController.current
    LaunchedEffect(vm, list) {
        snapshotFlow {
            Triple(list.layoutInfo.totalItemsCount, list.layoutInfo.viewportEndOffset,
                listOf(vm.bubbles.size, vm.proposal?.version, vm.proposal?.status, vm.execution?.status, vm.busy, vm.error, vm.pending))
        }.collectLatest {
            val last = list.layoutInfo.totalItemsCount - 1
            if (last >= 0) {
                list.animateScrollToItem(last)
                val info = list.layoutInfo
                val height = info.visibleItemsInfo.lastOrNull { it.index == last }?.size ?: 0
                val viewport = info.viewportEndOffset - info.viewportStartOffset
                if (height > viewport) list.animateScrollToItem(last, height - viewport)
            }
        }
    }
    val enabled = !vm.busy && vm.pending == null && vm.execution?.status != "RUNNING"
    Column(Modifier.fillMaxSize().padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        LazyColumn(Modifier.weight(1f).testTag("assistant-messages"), state = list, verticalArrangement = Arrangement.spacedBy(12.dp)) {
            if (vm.bubbles.isEmpty()) item {
                Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Bạn có thể tìm ảnh, rồi nhờ trợ lý lập đề xuất album. Kiểm tra đề xuất trước khi xác nhận.")
                    listOf("Tìm ảnh biển", "Tìm ảnh có thác nước", "Tạo album từ các ảnh vừa tìm").forEach { prompt ->
                        SuggestionChip(onClick = { vm.input = prompt; vm.send() }, enabled = enabled, label = { Text(prompt) })
                    }
                }
            }
            itemsIndexed(vm.bubbles) { index, bubble ->
                Row(Modifier.fillMaxWidth(), horizontalArrangement = if (bubble.user) Arrangement.End else Arrangement.Start) {
                    Surface(color = if (bubble.user) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surfaceVariant,
                        shape = MaterialTheme.shapes.medium, modifier = Modifier.fillMaxWidth(0.94f)) {
                        Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            Text(if (bubble.user) "Bạn" else "Trợ lý", style = MaterialTheme.typography.labelMedium)
                            Text(bubble.text)
                            val canSelect = !bubble.user && bubble.photos == vm.focusPhotos && bubble.photos.isNotEmpty() &&
                                index == vm.bubbles.indexOfLast { !it.user && it.photos.isNotEmpty() } && vm.proposal == null
                            NumberedPhotos(bubble.photos, bubble.unavailable, openPhoto = openPhoto,
                                selected = if (canSelect) vm.selected else null, selectionEnabled = enabled,
                                toggle = vm::select)
                        }
                    }
                }
            }
            if (vm.partialConsent) item {
                Card { Column(Modifier.padding(12.dp)) {
                    Text("Bạn có đồng ý dùng kết quả tìm kiếm chưa đầy đủ để lập đề xuất?")
                    Button(onClick = vm::consent, enabled = enabled) { Text("Đồng ý dùng kết quả một phần") }
                    TextButton(onClick = { vm.input = "Tìm lại ảnh với điều kiện khác" }, enabled = enabled) { Text("Nhập điều kiện khác") }
                } }
            }
            vm.card?.let { card -> item { ConditionCard(vm, card, enabled) } }
            vm.proposal?.let { proposal -> item {
                val expired = runCatching { java.time.OffsetDateTime.parse(proposal.expiresAt).toInstant().toEpochMilli() <= now }.getOrDefault(true)
                Card { Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Đề xuất album", style = MaterialTheme.typography.titleLarge)
                    Text("Phiên bản ${proposal.version} · Hết hạn ${displayDate(proposal.expiresAt)}")
                    Text(when (proposal.status) { "PENDING" -> if (expired) "Đã hết hạn · Hãy tạo đề xuất mới" else "Chờ bạn xác nhận"; "CANCELLED" -> "Đã hủy"; "EXPIRED" -> "Đã hết hạn"; else -> "Đã xác nhận" })
                    if (proposal.partial) Text("Đề xuất dựa trên kết quả tìm một phần.")
                    OutlinedTextField(vm.draftName, vm::editName, label = { Text("Tên album đề xuất") },
                        enabled = enabled && proposal.status == "PENDING" && !expired, modifier = Modifier.fillMaxWidth())
                    Text("${vm.draftPhotos.size} ảnh được chọn")
                    NumberedPhotos(proposal.photos, openPhoto = openPhoto,
                        selected = vm.draftPhotos.toSet().takeIf { proposal.status == "PENDING" },
                        selectionEnabled = enabled && !expired,
                        toggle = { if (enabled && !expired) vm.toggleProposalPhoto(it) })
                    if (proposal.status == "PENDING") {
                        if (vm.proposalDirty) Button(onClick = vm::saveProposal, enabled = enabled && !expired && vm.draftName.isNotBlank()) { Text("Lưu thay đổi đề xuất") }
                        else Button(onClick = vm::confirm, enabled = enabled && !expired) { Text("Xác nhận tạo album") }
                        Row {
                            TextButton(onClick = vm::cancel, enabled = enabled) { Text("Hủy đề xuất") }
                            TextButton(onClick = vm::refreshProposal, enabled = enabled) { Text("Tải lại đề xuất") }
                        }
                    }
                } }
            } }
            vm.execution?.let { result -> item {
                Card { Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(when (result.status) { "SUCCEEDED" -> "Đã tạo album"; "PARTIAL" -> "Đã thực hiện một phần"; "RUNNING" -> "Đang tạo album…"; else -> "Chưa thực hiện thành công" }, style = MaterialTheme.typography.titleMedium)
                    if (result.error.isNotBlank()) Text(result.error)
                    result.items.filter { it.status in setOf("FAILED", "UNAVAILABLE") }.forEach { item ->
                        Text("Ảnh số ${item.position}: ${item.error.ifBlank { "Không còn khả dụng" }}")
                    }
                    if (vm.executionStalled) Text("Máy chủ xử lý lâu hơn bình thường. Bạn có thể tiếp tục phần còn lại.")
                    if (vm.executionStalled || result.status in setOf("PARTIAL", "FAILED") && (result.retryable || result.items.any { it.retryable })) {
                        Button(onClick = vm::retryExecution, enabled = enabled || vm.executionStalled && !vm.busy && vm.pending == null) { Text("Thử lại phần chưa hoàn tất") }
                    }
                    if (result.albumId.isNotBlank() && result.status in setOf("SUCCEEDED", "PARTIAL")) {
                        Button(onClick = { openAlbum(result.albumId) }) { Text("Mở album") }
                    }
                } }
            } }
            if (vm.error.isNotEmpty()) item { Text(vm.error, color = MaterialTheme.colorScheme.error) }
            if (vm.canRetryTurn) item { Button(onClick = vm::retryTurn, enabled = enabled) { Text("Thử lại lượt này") } }
            if (vm.pending != null && !vm.busy) item { Button(onClick = vm::resend) { Text("Thử lại yêu cầu chưa có kết quả") } }
        }
        if (vm.busy) { LinearProgressIndicator(Modifier.fillMaxWidth()); Text("Trợ lý đang xử lý…") }
        if (vm.activeFilterSummary.isNotBlank()) Text(vm.activeFilterSummary, style = MaterialTheme.typography.bodySmall,
            maxLines = 2, overflow = TextOverflow.Ellipsis)
        if (vm.suggestedMessages.isNotEmpty() && enabled) LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            items(vm.suggestedMessages.size) { index ->
                val prompt = vm.suggestedMessages[index]
                SuggestionChip(onClick = { vm.input = prompt; vm.send() }, label = { Text(prompt) })
            }
        }
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.Bottom) {
            OutlinedTextField(vm.input, { vm.input = it }, label = { Text("Nhắn trợ lý") }, enabled = enabled, maxLines = 3,
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Send),
                keyboardActions = KeyboardActions(onSend = { vm.send(); keyboard?.hide() }), modifier = Modifier.weight(1f))
            FilledIconButton(onClick = { vm.send(); keyboard?.hide() }, enabled = enabled && vm.input.isNotBlank(),
                modifier = Modifier.padding(bottom = 4.dp).size(48.dp)) {
                Icon(Icons.AutoMirrored.Filled.Send, contentDescription = "Gửi")
            }
        }
    }
}

@Composable
private fun NumberedPhotos(ids: List<String>, unavailable: Set<String> = emptySet(), openPhoto: (String) -> Unit,
    selected: Set<String>? = null, selectionEnabled: Boolean = true, toggle: (String) -> Unit = {}) {
    val columns = if (ids.size == 1) 1 else 2
    ids.chunked(columns).forEachIndexed { row, photos ->
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            photos.forEachIndexed { column, id ->
                Column(Modifier.weight(1f)) {
                    val position = row * columns + column + 1
                    Box(Modifier.fillMaxWidth().aspectRatio(1f).clip(MaterialTheme.shapes.small)) {
                        if (id in unavailable) Text("Ảnh không còn khả dụng")
                        else SignedPhoto(id, Modifier.fillMaxSize(), onClick = { openPhoto(id) }, description = "Ảnh số $position")
                        if (selected != null) Checkbox(id in selected, { toggle(id) }, enabled = selectionEnabled,
                            modifier = Modifier.align(Alignment.TopEnd).padding(3.dp).size(36.dp)
                                .background(MaterialTheme.colorScheme.surface.copy(alpha = 0.94f), CircleShape)
                                .semantics { contentDescription = "Chọn ảnh số $position" })
                    }
                    Text("số $position", Modifier.padding(top = 4.dp), style = MaterialTheme.typography.labelMedium)
                }
            }
            repeat(columns - photos.size) { Spacer(Modifier.weight(1f)) }
        }
    }
}

@Composable
private fun ConditionCard(vm: AssistantViewModel, card: JSONObject, enabled: Boolean) {
    var photoPicker by remember { mutableStateOf(false) }
    var albumPicker by remember { mutableStateOf(false) }
    Card { Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("Bổ sung điều kiện", style = MaterialTheme.typography.titleMedium)
        card.strings("missingInfo").forEach { Text("Cần bổ sung: ${conditionLabel(it)}") }
        card.optJSONObject("fieldErrors")?.let { fields -> fields.keys().forEach { key ->
            Text("${conditionLabel(key)}: ${fields.optString(key).replace(Regex("^[A-Z_]+:\\s*"), "")}", color = MaterialTheme.colorScheme.error)
        } }
        if (vm.task in setOf("NONE", "SEARCH", "CREATE_ALBUM", "ADD_PHOTOS")) CriteriaFields(vm.criteria, enabled) { vm.criteria = it }
        if (vm.task in setOf("CREATE_ALBUM", "CREATE_EMPTY_ALBUM", "RENAME")) {
            OutlinedTextField(vm.albumName, { vm.albumName = it }, label = { Text("Tên album") }, enabled = enabled)
        }
        if (vm.task !in setOf("NONE", "SEARCH", "CREATE_EMPTY_ALBUM")) {
            OutlinedButton(onClick = { photoPicker = true }, enabled = enabled) { Text("Chọn ảnh (${vm.selected.size})") }
            if (vm.task != "CREATE_ALBUM") OutlinedButton(onClick = { albumPicker = true }, enabled = enabled) { Text(if (vm.selectedAlbum.isBlank()) "Chọn album" else "Đã chọn album") }
        }
        Button(onClick = vm::conditions, enabled = enabled) { Text("Gửi điều kiện") }
    } }
    if (photoPicker) AlertDialog(onDismissRequest = { photoPicker = false }, title = { Text("Chọn ảnh") },
        text = { PhotoSelection(vm.selected, vm::select, enabled, Modifier.height(360.dp)) },
        confirmButton = { TextButton(onClick = { photoPicker = false }) { Text("Xong") } })
    if (albumPicker) AlbumPicker(onDismiss = { albumPicker = false }) { vm.selectedAlbum = it; albumPicker = false }
}

@Composable
private fun AlbumPicker(onDismiss: () -> Unit, onSelect: (String) -> Unit) {
    var rows by remember { mutableStateOf<List<Album>>(emptyList()) }
    var page by remember { mutableIntStateOf(1) }
    var hasMore by remember { mutableStateOf(false) }
    var busy by remember { mutableStateOf(false) }
    var error by remember { mutableStateOf("") }
    var attempt by remember { mutableIntStateOf(0) }
    LaunchedEffect(page, attempt) {
        busy = true
        error = ""
        try { val result = AlbumsRepository().list(page); rows = (rows + result.items).distinctBy { it.id }; hasMore = result.hasMore }
        catch (e: kotlinx.coroutines.CancellationException) { throw e }
        catch (e: Exception) { error = e.userMessage() }
        finally { busy = false }
    }
    AlertDialog(onDismissRequest = onDismiss, title = { Text("Chọn album") }, text = {
        LazyColumn(Modifier.heightIn(max = 360.dp)) {
            items(rows.size) { index -> TextButton(onClick = { onSelect(rows[index].id) }) { Text(rows[index].name) } }
            if (busy) item { CircularProgressIndicator() }
            if (!busy && rows.isEmpty() && error.isBlank()) item { Text("Chưa có album nào.") }
            if (error.isNotBlank()) item { Text(error); TextButton(onClick = { attempt++ }) { Text("Thử lại") } }
            if (hasMore && !busy) item { TextButton(onClick = { page++ }) { Text("Xem thêm album") } }
        }
    }, confirmButton = { TextButton(onClick = onDismiss) { Text("Đóng") } })
}
