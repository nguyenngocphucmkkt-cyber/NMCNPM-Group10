package vn.group10.photos.core

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.grid.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import vn.group10.photos.feature.library.data.ApiLibraryRepository
import vn.group10.photos.feature.library.ui.LibraryViewModel

@Composable
fun PhotoSelection(selected: Set<String>, onSelect: (String) -> Unit, enabled: Boolean, modifier: Modifier = Modifier) {
    val vm: LibraryViewModel = viewModel(key = "photo-selection", factory = modelFactory {
        LibraryViewModel(ApiLibraryRepository(Network.client, Network.baseUrl), false)
    })
    val state by vm.state.collectAsState()
    LaunchedEffect(Unit) { vm.refresh() }
    Column(modifier) {
        Text("Đã chọn ${selected.size} ảnh")
        if (state.loading) LinearProgressIndicator(Modifier.fillMaxWidth())
        state.error?.let { Text(it.message); TextButton(onClick = vm::refresh) { Text("Tải lại") } }
        if (!state.loading && state.error == null && state.photos.isEmpty()) Text("Chưa có ảnh để chọn.")
        LazyVerticalGrid(GridCells.Adaptive(100.dp), Modifier.weight(1f)) {
            items(state.photos, key = { it.photoId }) { photo ->
                Column(Modifier.padding(4.dp).clickable(enabled = enabled) { onSelect(photo.photoId) }) {
                    SignedPhoto(photo.photoId, Modifier.fillMaxWidth().aspectRatio(1f))
                    Row { Checkbox(photo.photoId in selected, { if (enabled) onSelect(photo.photoId) }, enabled = enabled); Text(photo.name, maxLines = 1) }
                }
            }
        }
        if (state.nextCursor != null) TextButton(onClick = vm::loadMore, enabled = !state.loading) { Text("Xem thêm ảnh để chọn") }
    }
}
