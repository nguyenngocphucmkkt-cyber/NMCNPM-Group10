package vn.group10.photos.feature.library.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.ui.draw.clip
import androidx.compose.ui.layout.ContentScale
import coil.compose.AsyncImage
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.setValue
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.unit.dp
import vn.group10.photos.core.SignedPhoto
import vn.group10.photos.core.VisiblePolling
import vn.group10.photos.core.displayDate
import vn.group10.photos.core.provinces
import vn.group10.photos.feature.library.model.Photo
import vn.group10.photos.feature.library.model.SelectedFile
import vn.group10.photos.feature.library.model.UploadItemStatus
import vn.group10.photos.feature.library.model.formatBytes

@Composable
fun LibraryScreen(
    viewModel: LibraryViewModel,
    onOpenPhoto: (String) -> Unit,
    onUpload: () -> Unit,
    thumbnail: @Composable (Photo) -> Unit = { PhotoPlaceholder(it) },
) {
    val state by viewModel.state.collectAsState()
    LaunchedEffect(viewModel) { if (state.quota == null && state.photos.isEmpty() && !state.loading) viewModel.refresh() }
    VisiblePolling { viewModel.refreshPending() }
    Column(Modifier.fillMaxSize().padding(12.dp)) {
        if (viewModel.usingFake) FakeDataBanner()
        state.quota?.let { quota ->
            Text("Đã dùng ${formatBytes(quota.usedBytes)} / ${formatBytes(quota.limitBytes)}")
            LinearProgressIndicator(progress = { quota.usedFraction }, modifier = Modifier.fillMaxWidth())
        }
        Row(Modifier.fillMaxWidth().padding(vertical = 8.dp), horizontalArrangement = Arrangement.End) {
            Button(onClick = onUpload) { Text("Tải ảnh") }
        }
        state.error?.let { Text("Không tải được thư viện: ${it.message}", color = MaterialTheme.colorScheme.error) }
        if (state.error != null) TextButton(onClick = { if (state.photos.isNotEmpty() && state.nextCursor != null) viewModel.loadMore() else viewModel.refresh() }) { Text("Tải lại thư viện") }
        if (state.loading) LinearProgressIndicator(Modifier.fillMaxWidth())
        if (!state.loading && state.photos.isEmpty() && state.error == null) Text("Chưa có ảnh nào.")
        LazyVerticalGrid(columns = GridCells.Adaptive(152.dp), modifier = Modifier.weight(1f).testTag("library-photos")) {
            items(state.photos, key = { it.photoId }) { photo ->
                Column(Modifier.padding(4.dp).testTag("library-photo").clickable { onOpenPhoto(photo.photoId) }) {
                    Box(Modifier.clip(RoundedCornerShape(16.dp))) { thumbnail(photo) }
                    Text(photo.name, maxLines = 1, style = MaterialTheme.typography.bodySmall)
                    Text(photo.analysis.label, maxLines = 2, style = MaterialTheme.typography.labelSmall)
                }
            }
        }
        if (state.nextCursor != null) OutlinedButton(onClick = viewModel::loadMore) { Text("Xem thêm") }
    }
}

@Composable
fun PhotoPlaceholder(photo: Photo) {
    Box(
        Modifier.fillMaxWidth().aspectRatio(1f).background(MaterialTheme.colorScheme.surfaceVariant),
        contentAlignment = Alignment.Center,
    ) { Text(if (photo.thumbnailAvailable) "Ảnh thu nhỏ" else "Chưa có ảnh thu nhỏ", style = MaterialTheme.typography.labelSmall) }
}

@Composable
fun FakeDataBanner() {
    Text(
        "Dữ liệu giả (FakeLibraryRepository) – không phải API thật",
        color = MaterialTheme.colorScheme.onErrorContainer,
        modifier = Modifier.fillMaxWidth().background(MaterialTheme.colorScheme.errorContainer).padding(6.dp),
    )
}

/**
 * Màn tải ảnh. describe() chuyển Uri do trình chọn tệp trả về thành tên/kích thước
 * (ContentUriUploadSource.describe), Uri không mô tả được bị bỏ qua và báo số lượng.
 */
@Composable
fun UploadScreen(viewModel: UploadViewModel, describe: (android.net.Uri) -> SelectedFile?, onDone: () -> Unit) {
    val state by viewModel.state.collectAsState()
    val selectionNotice by viewModel.selectionNotice.collectAsState()
    val selected by viewModel.selection.collectAsState()
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.OpenMultipleDocuments()) { uris ->
        val files = uris.mapNotNull(describe)
        viewModel.selectFiles(files, uris.size - files.size)
    }
    Column(Modifier.fillMaxSize().padding(12.dp)) {
        Button(enabled = !state.running, onClick = {
            picker.launch(arrayOf("image/jpeg", "image/png"))
        }) { Text("Chọn ảnh JPEG/PNG") }
        selectionNotice?.let { Text(it, color = MaterialTheme.colorScheme.error) }
        state.batchError?.let { Text(it.message, color = MaterialTheme.colorScheme.error) }
        if (state.summary.isNotEmpty()) Text(state.summary, modifier = Modifier.padding(vertical = 8.dp))
        if (selected.isNotEmpty()) {
            Text("Đã chọn ${selected.size} ảnh · ${formatBytes(selected.sumOf { it.sizeBytes })}",
                style = MaterialTheme.typography.titleMedium, modifier = Modifier.padding(vertical = 12.dp))
            LazyVerticalGrid(GridCells.Adaptive(100.dp), Modifier.weight(1f),
                horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(selected, key = { it.sourceKey }) { file ->
                    androidx.compose.material3.OutlinedCard(onClick = { viewModel.removeFile(file.sourceKey) }) {
                        AsyncImage(model = android.net.Uri.parse(file.sourceKey), contentDescription = "Bỏ chọn ${file.name}",
                            contentScale = ContentScale.Crop, modifier = Modifier.fillMaxWidth().aspectRatio(1f))
                        Text(file.name, Modifier.padding(6.dp), maxLines = 2)
                    }
                }
            }
            Button(onClick = viewModel::confirmSelection, modifier = Modifier.fillMaxWidth()) { Text("Tải ${selected.size} ảnh lên") }
            TextButton(onClick = viewModel::clearSelection, modifier = Modifier.fillMaxWidth()) { Text("Hủy chọn") }
        } else LazyColumn(Modifier.weight(1f)) {
            items(state.rows, key = { it.itemId }) { row ->
                val status = when (row.status) {
                    UploadItemStatus.PENDING -> "Chờ tải"
                    UploadItemStatus.UPLOADING -> "Đang tải"
                    UploadItemStatus.STORED -> "Đã lưu (phân tích chạy nền)"
                    UploadItemStatus.FAILED -> "Lỗi: ${row.error?.message ?: "không rõ"}"
                }
                Text("${row.name} · ${formatBytes(row.sizeBytes)} · $status", modifier = Modifier.padding(4.dp))
            }
        }
        if (state.canRetry) {
            Button(onClick = viewModel::retryFailed) { Text("Thử lại các mục chưa lưu") }
        }
        OutlinedButton(onClick = onDone) { Text("Về thư viện") }
    }
}

@OptIn(androidx.compose.foundation.layout.ExperimentalLayoutApi::class)
@Composable
fun PhotoDetailScreen(viewModel: PhotoDetailViewModel, onDeleted: () -> Unit = {}) {
    val state by viewModel.state.collectAsState()
    var dialog by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf("") }
    var newName by androidx.compose.runtime.remember { androidx.compose.runtime.mutableStateOf("") }
    LaunchedEffect(state.deleted) { if (state.deleted) onDeleted() }
    if (dialog.isNotEmpty()) {
        val rename = dialog == "rename"
        androidx.compose.material3.AlertDialog(onDismissRequest = { dialog = "" },
            title = { Text(if (rename) "Đổi tên ảnh" else "Xóa ảnh này?") },
            text = {
                if (rename) androidx.compose.material3.OutlinedTextField(newName, { newName = it }, singleLine = true,
                    label = { Text("Tên ảnh") }, isError = newName.length > 255)
                else Text("Ảnh sẽ được xóa khỏi thư viện và các album.")
            },
            confirmButton = { TextButton(enabled = !rename || newName.isNotBlank() && newName.length <= 255,
                onClick = { dialog = ""; if (rename) viewModel.edit(name = newName.trim()) else viewModel.delete() }) {
                Text(if (rename) "Lưu" else "Xóa ảnh")
            } },
            dismissButton = { TextButton(onClick = { dialog = "" }) { Text("Hủy") } })
    }
    LaunchedEffect(viewModel) { viewModel.load() }
    VisiblePolling { viewModel.refreshPending() }
    val context = LocalContext.current
    val catalog = remember { provinces(context) }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(12.dp)) {
        state.error?.let { Text(it.message, color = MaterialTheme.colorScheme.error) }
        if (state.photo == null && state.error == null) LinearProgressIndicator(Modifier.fillMaxWidth())
        if (state.error != null) TextButton(onClick = viewModel::load) { Text("Tải lại ảnh") }
        state.photo?.let { photo ->
            SignedPhoto(photo.photoId, Modifier.fillMaxWidth(), variant = "original", naturalAspect = true, description = photo.name)
            if (state.deletePending) {
                Text("Đang kiểm tra việc xóa ảnh.")
                if (!state.saving) OutlinedButton(onClick = viewModel::delete) { Text("Kiểm tra lại") }
            } else {
                androidx.compose.foundation.layout.FlowRow {
                    TextButton(enabled = !state.saving, onClick = { viewModel.edit(favorite = !photo.isFavorite) }) {
                        Text(if (photo.isFavorite) "♥ Đã yêu thích" else "♡ Yêu thích")
                    }
                    TextButton(enabled = !state.saving, onClick = { newName = photo.name; dialog = "rename" }) { Text("Đổi tên") }
                    TextButton(enabled = !state.saving, onClick = { dialog = "delete" }) { Text("Xóa ảnh", color = MaterialTheme.colorScheme.error) }
                }
            }
            state.refreshError?.let {
                Text("Chưa cập nhật được thông tin: ${it.message}", color = MaterialTheme.colorScheme.error)
                if (!state.deletePending) TextButton(onClick = viewModel::load) { Text("Cập nhật thông tin") }
            }
            Column(Modifier.padding(top = 16.dp)) {
                PhotoInfoRow("Tên ảnh", photo.name)
                PhotoInfoRow("Kích thước", formatBytes(photo.sizeBytes))
                PhotoInfoRow("Ngày tải lên", displayDate(photo.uploadedAt))
                PhotoInfoRow("Ngày chụp", displayDate(photo.capturedAt))
                PhotoInfoRow("Tỉnh/thành", catalog.find { it.code == photo.provinceCode }?.name ?: "Chưa có thông tin")
                PhotoInfoRow("Trạng thái", photo.analysis.label)
            }
        }
    }
}

@Composable
private fun PhotoInfoRow(label: String, value: String) {
    Row(Modifier.fillMaxWidth().padding(vertical = 8.dp)) {
        Text(label, Modifier.width(112.dp), color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodyMedium)
        Text(value, Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium)
    }
}
