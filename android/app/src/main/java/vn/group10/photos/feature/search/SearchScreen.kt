package vn.group10.photos.feature.search

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import kotlinx.coroutines.launch
import java.io.IOException
import org.json.JSONException
import vn.group10.photos.core.Network
import androidx.compose.foundation.lazy.grid.*
import vn.group10.photos.core.SignedPhoto
import vn.group10.photos.core.provinces
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.Alignment

class SearchViewModel : ViewModel() {
    var fields by mutableStateOf(Conditions()); private set
    var busy by mutableStateOf(false); private set
    var page by mutableStateOf<SearchPage?>(null); private set
    var history by mutableStateOf<List<HistoryItem>?>(null); private set
    var error by mutableStateOf(""); private set
    var consent by mutableStateOf(false); private set
    private var pending: SearchAttempt? = null
    fun edit(value: Conditions) {
        history=null
        fields=value
        pending=null
        page=null
        error=""
        consent=false
    }
    private fun load(action: suspend () -> Unit) {
        if (busy) return
        busy=true
        error=""
        viewModelScope.launch {
            try { action() }
            catch(e: ApiFailure) {
                consent=e.code=="PARTIAL_CONSENT_REQUIRED"
                error=e.message.orEmpty()
                if (!consent && e.code!="RATE_LIMITED") pending=null
            }
            catch(e: IOException) { error="Mất kết nối. Hãy thử lại." }
            catch(e: JSONException) { error="Máy chủ trả dữ liệu không hợp lệ." }
            finally { busy=false }
        }
    }
    fun submit(repo: SearchRepository, allowPartial:Boolean=false) = load {
        val attempt=pending?.takeIf { it.partial==allowPartial } ?: SearchAttempt(fields,allowPartial)
        pending=attempt
        consent=false
        page=null
        page=repo.search(attempt)
        if (page?.historySaved == true) pending=null
        history=null
    }
    fun retryHistory(repo: SearchRepository) = load {
        val attempt = pending ?: return@load
        val result = repo.search(attempt)
        if (result.historySaved) {
            page = page?.copy(historySaved = true)
            pending = null
        }
    }
    fun showHistory(repo: SearchRepository) = load {
        val rows = repo.history()
        history = rows
        page = null
        consent = false
    }
    fun open(repo: SearchRepository,id:String) = load {
        val row = history?.firstOrNull { it.id == id }
        page = repo.page(id, 0)
        fields = row?.criteria ?: fields
        history = null
        consent=false
        pending=null
    }
    fun remove(repo: SearchRepository, id: String) = load {
        repo.delete(id)
        history = history?.filterNot { it.id == id }
    }
    fun more(repo: SearchRepository) = load {
        val old=page ?: return@load
        val next=old.next ?: return@load
        val extra=repo.page(old.id,next)
        page=extra.copy(hits=old.hits+extra.hits)
    }
}

@Composable
fun SearchScreen(openPhoto: ((String) -> Unit)? = null, repository: (String) -> SearchRepository = { SearchRepository(it) },
    thumbnail: (@Composable (String) -> Unit)? = null) {
    val session by Network.session.collectAsState()
    val current = session
    if (current == null) { Text("Đăng nhập để tìm trong thư viện của bạn."); return }
    val vm: SearchViewModel = viewModel(key = "search-" + current.scope)
    val repo = remember(current.scope, current.accessToken) { repository(current.accessToken) }
    val context = LocalContext.current
    val catalog = remember { provinces(context) }
    val keyboard = LocalSoftwareKeyboardController.current
    var deleteItem by remember(current.scope) { mutableStateOf<HistoryItem?>(null) }
    deleteItem?.let { row ->
        AlertDialog(onDismissRequest = { deleteItem = null }, title = { Text("Xóa lượt tìm này?") },
            text = { Text(historyLabel(row, catalog)) },
            confirmButton = { TextButton(onClick = { deleteItem = null; vm.remove(repo, row.id) }) { Text("Xóa") } },
            dismissButton = { TextButton(onClick = { deleteItem = null }) { Text("Hủy") } })
    }
    val showingFilters = vm.page == null && vm.history == null
    androidx.activity.compose.BackHandler(!showingFilters && !vm.busy) { vm.edit(vm.fields) }
    Column(Modifier.fillMaxSize()) {
    LazyVerticalGrid(
        columns = GridCells.Fixed(2), modifier = Modifier.weight(1f).testTag("search-results"),
        contentPadding = PaddingValues(12.dp), horizontalArrangement = Arrangement.spacedBy(8.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        item(span = { GridItemSpan(maxLineSpan) }) {
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                if (vm.page == null && vm.history == null) {
                CriteriaFields(vm.fields, !vm.busy, vm::edit)
                if (!vm.fields.validDates) Text("Ngày kết thúc phải bằng hoặc sau ngày bắt đầu.", color = MaterialTheme.colorScheme.error)
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                    Button(enabled = !vm.busy && vm.fields.ready(), onClick = { vm.submit(repo); keyboard?.hide() }) {
                        Text(if (vm.busy) "Đang xử lý…" else "Tìm ảnh")
                    }
                    TextButton(enabled = !vm.busy, onClick = { vm.showHistory(repo) }) { Text("Lịch sử tìm kiếm") }
                }
                } else {
                    Text(if (vm.history != null) "Lịch sử tìm kiếm" else "Kết quả tìm kiếm",
                        style = MaterialTheme.typography.headlineSmall)
                    if (vm.page != null) {
                        Surface(shape = MaterialTheme.shapes.large, color = MaterialTheme.colorScheme.surfaceContainerLowest) {
                            Text(historyLabel(HistoryItem("", "", vm.fields), catalog), Modifier.fillMaxWidth().padding(16.dp))
                        }
                    }
                    if (vm.history != null) TextButton(onClick = { vm.edit(vm.fields) }, enabled = !vm.busy) {
                        Text("Về điều kiện tìm kiếm")
                    }
                }
                if (vm.error.isNotEmpty()) Text(vm.error, color = MaterialTheme.colorScheme.error)
                if (vm.consent) OutlinedButton(enabled = !vm.busy, onClick = { vm.submit(repo, true) }) {
                    Text("Đồng ý tìm bằng điều kiện còn lại")
                }
            }
        }
        vm.history?.let { rows ->
            if (rows.isEmpty()) item(span = { GridItemSpan(maxLineSpan) }) { Text("Chưa có lượt tìm.") }
            items(rows, key = { "history-${it.id}" }, span = { GridItemSpan(maxLineSpan) }) { row ->
                OutlinedCard(onClick = { vm.open(repo, row.id) }, enabled = !vm.busy, modifier = Modifier.fillMaxWidth()) {
                    Row(Modifier.fillMaxWidth().padding(start = 12.dp), verticalAlignment = Alignment.CenterVertically) {
                        Text(historyLabel(row, catalog), Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium)
                        TextButton(onClick = { deleteItem = row }, enabled = !vm.busy) { Text("Xóa") }
                    }
                }
            }
        }
        vm.page?.let { page ->
            item(span = { GridItemSpan(maxLineSpan) }) {
                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    if (!page.historySaved) {
                        Text("Chưa lưu được lượt này vào lịch sử.")
                        TextButton(onClick = { vm.retryHistory(repo) }, enabled = !vm.busy) { Text("Thử lưu lại") }
                    }
                    if ("indexing" in page.missing) {
                        Text("Một số ảnh đang được phân tích.")
                        TextButton(onClick = { vm.submit(repo) }, enabled = !vm.busy) { Text("Tìm lại") }
                    }
                    if ("contentText" in page.missing) Text("Chưa tìm theo mô tả ảnh.")
                    Text(if (page.partial && page.total == 0) "Chưa tìm thấy ảnh trong phần đã xử lý." else if (page.total == 0) "Không có ảnh phù hợp." else "Tìm thấy ${page.total} ảnh", style = MaterialTheme.typography.titleMedium)
                }
            }
            items(page.hits, key = { "hit-${it.id}-${it.position}" }) { hit ->
                var photoName by remember(current.scope, hit.id) { mutableStateOf("") }
                Card(onClick = { openPhoto?.invoke(hit.id) }, enabled = hit.available && openPhoto != null) {
                    if (hit.available) {
                        if (thumbnail != null) thumbnail(hit.id)
                        else SignedPhoto(hit.id, Modifier.fillMaxWidth().aspectRatio(1.15f),
                            description = photoName.ifBlank { "Ảnh ${hit.position}" }, onName = { photoName = it })
                    } else Box(Modifier.fillMaxWidth().aspectRatio(1f), contentAlignment = Alignment.Center) {
                        Text("Ảnh không còn khả dụng", Modifier.padding(4.dp), style = MaterialTheme.typography.labelSmall)
                    }
                    Text(if (hit.available && photoName.isNotBlank()) photoName else "Ảnh ${hit.position}", Modifier.padding(8.dp), maxLines = 1, overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis, style = MaterialTheme.typography.labelMedium)
                }
            }
            if (page.next != null) item(span = { GridItemSpan(maxLineSpan) }) {
                OutlinedButton(enabled = !vm.busy, onClick = { vm.more(repo) }) { Text("Xem thêm ảnh") }
            }
        }
    }
    if (vm.page != null) FilledTonalButton(onClick = { vm.edit(vm.fields) }, enabled = !vm.busy,
        modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp)) {
        Text("Sửa điều kiện tìm kiếm")
    }
    }
}
