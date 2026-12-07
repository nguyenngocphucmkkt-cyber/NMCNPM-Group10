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

class SearchViewModel : ViewModel() {
    var fields by mutableStateOf(Conditions()); private set
    var busy by mutableStateOf(false); private set
    var page by mutableStateOf<SearchPage?>(null); private set
    var history by mutableStateOf<List<HistoryItem>?>(null); private set
    var error by mutableStateOf(""); private set
    var consent by mutableStateOf(false); private set
    private var pending: SearchAttempt? = null
    fun edit(value: Conditions) {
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
        pending=null
        history=null
    }
    fun showHistory(repo: SearchRepository) = load { history=repo.history() }
    fun open(repo: SearchRepository,id:String) = load {
        page=repo.page(id,0)
        consent=false
        pending=null
    }
    fun more(repo: SearchRepository) = load {
        val old=page ?: return@load
        val next=old.next ?: return@load
        val extra=repo.page(old.id,next)
        page=extra.copy(hits=old.hits+extra.hits)
    }
}

@Composable
fun SearchScreen(openPhoto: ((String)->Unit)? = null, repository: (String)->SearchRepository = { SearchRepository(it) }) {
    val session by Network.session.collectAsState()
    val current=session
    if(current==null) { Text("Đăng nhập để tìm trong thư viện của bạn."); return }
    val vm:SearchViewModel=viewModel(key="search-"+current.scope)
    val repo=remember(current.accessToken){ repository(current.accessToken) }
    val f=vm.fields
    Column(verticalArrangement=Arrangement.spacedBy(8.dp)) {
        OutlinedTextField(f.description,{vm.edit(f.copy(description=it))},enabled=!vm.busy,label={Text("Mô tả ảnh")})
        OutlinedTextField(f.ocr,{vm.edit(f.copy(ocr=it))},enabled=!vm.busy,label={Text("Chữ trong ảnh")})
        OutlinedTextField(f.province,{vm.edit(f.copy(province=it))},enabled=!vm.busy,label={Text("Mã tỉnh/thành")})
        Row { Checkbox(f.captured,{vm.edit(f.copy(captured=it))},enabled=!vm.busy)
            Text(if(f.captured) "Lọc theo ngày chụp" else "Lọc theo ngày tải lên") }
        OutlinedTextField(f.from,{vm.edit(f.copy(from=it))},enabled=!vm.busy,label={Text("Từ ngày (YYYY-MM-DD)")})
        OutlinedTextField(f.to,{vm.edit(f.copy(to=it))},enabled=!vm.busy,label={Text("Đến ngày (YYYY-MM-DD)")})
        Button(enabled=!vm.busy && f.ready(),onClick={vm.submit(repo)}) { Text(if(vm.busy) "Đang xử lý…" else "Tìm ảnh") }
        if(vm.error.isNotEmpty()) Text(vm.error)
        if(vm.consent) OutlinedButton(enabled=!vm.busy,onClick={vm.submit(repo,true)}) {Text("Đồng ý tìm bằng điều kiện còn lại")}
        TextButton(enabled=!vm.busy,onClick={vm.showHistory(repo)}) {Text("Lịch sử tìm kiếm")}
        vm.history?.let { rows ->
            if(rows.isEmpty()) Text("Chưa có lượt tìm.")
            rows.forEach { row -> TextButton(enabled=!vm.busy,onClick={vm.open(repo,row.id)}) { Text(row.label) } }
        }
        vm.page?.let { page ->
            if(page.partial) Text("Kết quả một phần · Chưa tìm theo mô tả.")
            Text(if(page.total==0) "Không có ảnh phù hợp." else "Tìm thấy "+page.total+" ảnh")
            page.hits.forEach { hit ->
                val label=if(hit.available) "Ảnh "+hit.position+" · "+hit.id.takeLast(8) else "Ảnh không còn khả dụng"
                if(openPhoto!=null && hit.available) TextButton(onClick={openPhoto(hit.id)}){Text(label)}
                else Text(label)
            }
            if(page.next!=null) OutlinedButton(enabled=!vm.busy,onClick={vm.more(repo)}) {Text("Xem thêm ảnh")}
        }
    }
}
