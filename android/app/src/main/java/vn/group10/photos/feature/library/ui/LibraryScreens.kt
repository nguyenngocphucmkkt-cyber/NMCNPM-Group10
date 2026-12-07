package vn.group10.photos.feature.library.ui

import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.grid.GridCells
import androidx.compose.foundation.lazy.grid.LazyVerticalGrid
import androidx.compose.foundation.lazy.grid.items
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.Button
import androidx.compose.material3.LinearProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import vn.group10.photos.feature.library.model.Photo
import vn.group10.photos.feature.library.model.SelectedFile
import vn.group10.photos.feature.library.model.UploadItemStatus
import vn.group10.photos.feature.library.model.formatBytes

/**
 * Các composable độc lập của feature thư viện. Ảnh thumbnail thật cần thư viện tải ảnh mà shell
 * của Huy chọn (ví dụ Coil); bản này hiển thị ô thay thế và nhận slot thumbnail từ bên ngoài.
 */
@Composable
fun LibraryScreen(
    viewModel: LibraryViewModel,
    onOpenPhoto: (String) -> Unit,
    onUpload: () -> Unit,
    thumbnail: @Composable (Photo) -> Unit = { PhotoPlaceholder(it) },
) {
    val state by viewModel.state.collectAsState()
    LaunchedEffect(Unit) { viewModel.refresh() }
    Column(Modifier.fillMaxSize().padding(12.dp)) {
        if (viewModel.usingFake) FakeDataBanner()
        state.quota?.let { quota ->
            Text("Đã dùng ${formatBytes(quota.usedBytes)} / ${formatBytes(quota.limitBytes)}")
            LinearProgressIndicator(progress = { quota.usedFraction }, modifier = Modifier.fillMaxWidth())
        }
        Row(Modifier.fillMaxWidth().padding(vertical = 8.dp), horizontalArrangement = Arrangement.SpaceBetween) {
            Text("Thư viện", style = MaterialTheme.typography.titleLarge)
            Button(onClick = onUpload) { Text("Tải ảnh") }
        }
        state.error?.let { Text("Không tải được thư viện: ${it.message}", color = MaterialTheme.colorScheme.error) }
        if (!state.loading && state.photos.isEmpty() && state.error == null) Text("Chưa có ảnh nào.")
        LazyVerticalGrid(columns = GridCells.Adaptive(110.dp), modifier = Modifier.weight(1f)) {
            items(state.photos, key = { it.photoId }) { photo ->
                Column(Modifier.padding(4.dp).clickable { onOpenPhoto(photo.photoId) }) {
                    thumbnail(photo)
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
    ) { Text(if (photo.thumbnailAvailable) "Đang tải" else "Chưa có ảnh thu nhỏ", style = MaterialTheme.typography.labelSmall) }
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
 * Màn tải ảnh. describe() chuyển Uri do Photo Picker trả về thành tên/kích thước
 * (ContentUriUploadSource.describe), Uri không mô tả được bị bỏ qua và báo số lượng.
 */
@Composable
fun UploadScreen(viewModel: UploadViewModel, describe: (android.net.Uri) -> SelectedFile?, onDone: () -> Unit) {
    val state by viewModel.state.collectAsState()
    val picker = rememberLauncherForActivityResult(ActivityResultContracts.PickMultipleVisualMedia()) { uris ->
        viewModel.upload(uris.mapNotNull(describe))
    }
    Column(Modifier.fillMaxSize().padding(12.dp)) {
        Button(enabled = !state.running, onClick = {
            picker.launch(PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly))
        }) { Text("Chọn ảnh JPEG/PNG") }
        state.batchError?.let { Text(it.message, color = MaterialTheme.colorScheme.error) }
        if (state.summary.isNotEmpty()) Text(state.summary, modifier = Modifier.padding(vertical = 8.dp))
        LazyColumn(Modifier.weight(1f)) {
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

@Composable
fun PhotoDetailScreen(viewModel: PhotoDetailViewModel, image: @Composable (String) -> Unit = {}) {
    val state by viewModel.state.collectAsState()
    LaunchedEffect(Unit) { viewModel.load() }
    Column(Modifier.fillMaxSize().padding(12.dp)) {
        state.error?.let { Text(it.message, color = MaterialTheme.colorScheme.error) }
        state.photo?.let { photo ->
            state.url?.let { image(it.url) }
            Text(photo.name, style = MaterialTheme.typography.titleMedium)
            Text("Kích thước: ${formatBytes(photo.sizeBytes)}")
            Text("Ngày tải lên: ${photo.uploadedAt}")
            Text("Ngày chụp: ${photo.capturedAt ?: "Chưa có thông tin"}")
            Text("Tỉnh/thành: ${photo.provinceCode ?: "Chưa có thông tin"}")
            Text(photo.analysis.label)
        }
    }
}
