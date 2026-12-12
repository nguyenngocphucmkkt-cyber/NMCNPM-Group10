package vn.group10.photos.feature.albums

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.grid.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.viewmodel.compose.viewModel
import vn.group10.photos.core.*
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.style.TextOverflow

@Composable
fun AlbumsScreen(openPhoto: (String) -> Unit, initialAlbum: String? = null, vm: AlbumsViewModel = viewModel()) {
    LaunchedEffect(initialAlbum) {
        if (initialAlbum != null && vm.album?.id != initialAlbum) vm.open(initialAlbum)
        else if (vm.albums.isEmpty() && vm.album == null && vm.form.isEmpty()) vm.load()
    }
    val album = vm.album
    Column(Modifier.fillMaxSize().padding(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        if (vm.busy) LinearProgressIndicator(Modifier.fillMaxWidth())
        if (vm.error.isNotEmpty()) Text(vm.error, color = MaterialTheme.colorScheme.error)
        if (vm.pending != null && !vm.busy) OutlinedButton(onClick = vm::resend) { Text("Gửi lại thao tác chưa có kết quả") }
        val editable = !vm.busy && vm.pending == null
        if (vm.form.isNotEmpty()) {
            if (vm.form != "add") OutlinedTextField(vm.name, { vm.name = it }, label = { Text("Tên album") }, enabled = editable, modifier = Modifier.fillMaxWidth())
            if (vm.form != "rename") PhotoSelection(vm.selected, vm::select, editable, Modifier.weight(1f))
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = vm::save, enabled = editable && (if (vm.form == "add") vm.selected.isNotEmpty() else vm.name.isNotBlank())) { Text("Lưu album") }
                TextButton(onClick = { vm.back() }, enabled = editable) { Text("Quay lại") }
            }
        } else if (album == null) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(onClick = { vm.startForm("create") }, enabled = editable) { Text("Tạo album") }
                TextButton(onClick = { vm.load() }, enabled = editable) { Text("Làm mới") }
            }
            if (!vm.busy && vm.albums.isEmpty() && vm.error.isEmpty()) Text("Chưa có album nào.")
            LazyColumn(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                items(vm.albums, key = { it.id }) { row ->
                    Card(onClick = { if (editable) vm.open(row.id) }, modifier = Modifier.fillMaxWidth()) {
                        Row(Modifier.padding(12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
                            if (row.cover.isNotBlank()) SignedPhoto(row.cover, Modifier.size(72.dp).clip(MaterialTheme.shapes.medium))
                            else Surface(Modifier.size(72.dp), shape = MaterialTheme.shapes.medium, color = MaterialTheme.colorScheme.surfaceVariant) {
                                Box(contentAlignment = Alignment.Center) { Text("Chưa có ảnh", style = MaterialTheme.typography.labelSmall) }
                            }
                            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                Text(row.name, style = MaterialTheme.typography.titleMedium, maxLines = 2, overflow = TextOverflow.Ellipsis)
                                Text("${row.count} ảnh", style = MaterialTheme.typography.bodyMedium)
                                Text("Ngày tạo: ${displayDate(row.createdAt)}", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                    }
                }
            }
            if (vm.hasMore) OutlinedButton(onClick = { vm.load(true) }, enabled = editable) { Text("Xem thêm album") }
        } else {
            val cover = album.cover.ifBlank { album.photos.firstOrNull().orEmpty() }
            if (cover.isNotBlank()) {
                SignedPhoto(cover, Modifier.fillMaxWidth().heightIn(max = 188.dp).aspectRatio(2.1f)
                    .clip(MaterialTheme.shapes.extraLarge), onClick = { openPhoto(cover) }, description = "Ảnh bìa ${album.name}")
            }
            Text("${album.count} ảnh · ${displayDate(album.createdAt)}", style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
            Row(horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                TextButton(onClick = { vm.startForm("rename") }, enabled = editable) { Text("Đổi tên") }
                TextButton(onClick = { vm.startForm("add") }, enabled = editable) { Text("Thêm ảnh") }
                TextButton(onClick = { vm.deleteDialog = true }, enabled = editable) { Text("Xóa album") }
            }
            if (album.photos.isEmpty()) Text("Album chưa có ảnh.")
            LazyVerticalGrid(GridCells.Adaptive(110.dp), Modifier.weight(1f)) {
                items(album.photos, key = { it }) { id -> Column(Modifier.padding(4.dp).testTag("album-photo")) {
                    SignedPhoto(id, Modifier.fillMaxWidth().aspectRatio(1f).clip(MaterialTheme.shapes.medium), onClick = { openPhoto(id) })
                    Row { Checkbox(id in vm.selected, { vm.select(id) }, enabled = editable); Text("Chọn", Modifier.clickable(enabled = editable) { vm.select(id) }) }
                } }
            }
            if (vm.selected.isNotEmpty()) OutlinedButton(onClick = vm::save, enabled = editable) { Text("Gỡ ${vm.selected.size} ảnh khỏi album") }
            if (album.hasMore) TextButton(onClick = vm::morePhotos, enabled = editable) { Text("Xem thêm ảnh") }
            TextButton(onClick = { vm.back() }, enabled = editable) { Text("Danh sách album") }
        }
    }
    if (vm.deleteDialog) AlertDialog(onDismissRequest = { vm.deleteDialog = false }, title = { Text("Xóa album?") },
        text = { Text("Album sẽ bị xóa. Các ảnh vẫn nằm trong thư viện.") },
        confirmButton = { TextButton(onClick = vm::delete) { Text("Xác nhận xóa") } },
        dismissButton = { TextButton(onClick = { vm.deleteDialog = false }) { Text("Giữ album") } })
}
