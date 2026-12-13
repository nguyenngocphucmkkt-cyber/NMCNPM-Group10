package vn.group10.photos.feature.library.domain

import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import vn.group10.photos.feature.library.data.LibraryRepository
import vn.group10.photos.feature.library.data.UploadSource
import vn.group10.photos.feature.library.data.contentTypeFor
import vn.group10.photos.feature.library.model.ApiError
import vn.group10.photos.feature.library.model.LibraryResult
import vn.group10.photos.feature.library.model.Quota
import vn.group10.photos.feature.library.model.UploadItemStatus
import vn.group10.photos.feature.library.model.UploadPlanner
import vn.group10.photos.feature.library.model.UploadRow
import vn.group10.photos.feature.library.model.UploadSession

/**
 * Điều phối U006 phía app: giữ chỗ cả lô, truyền tuần tự từng mục, thử lại chỉ mục lỗi.
 * Không phụ thuộc Android để test được bằng JVM; ViewModel chỉ gọi các hàm suspend ở đây.
 */
class UploadCoordinator(private val repository: LibraryRepository, private val source: UploadSource) {
    data class State(
        val session: UploadSession? = null,
        val rows: List<UploadRow> = emptyList(),
        val quota: Quota? = null,
        val batchError: ApiError? = null,
        val running: Boolean = false,
        /** Mục bị từ chối ngay trên máy; không bao giờ gửi. */
        val rejected: Set<String> = emptySet(),
        /** Giữ lỗi cục bộ không thể thử lại khi đối chiếu các mục còn lại với server. */
        val localRows: List<UploadRow> = emptyList(),
    ) {
        val summary: String get() = if (rows.isEmpty()) "" else UploadPlanner.summary(rows)

        /** Còn mục chưa lưu mà có thể gửi lại (kể cả khi chưa đối chiếu được với server). */
        val canRetry: Boolean get() = !running && session != null && rows.any { it.canRetry && it.itemId !in rejected }
    }

    private val _state = MutableStateFlow(State())
    val state: StateFlow<State> = _state.asStateFlow()

    /**
     * Bắt đầu lượt mới. Mất mạng ở bất kỳ bước nào thì giữ session để thử lại cùng requestId/itemId.
     * Server từ chối CẢ LÔ (422) nếu một tên không phải .jpg/.jpeg/.png hoặc lô quá 100 mục, nên các mục
     * không hỗ trợ từ trình chọn tệp bị loại trước khi giữ chỗ và chỉ báo lỗi trên máy.
     */
    suspend fun start(session: UploadSession) {
        val (supported, unsupported) = session.entries.partition { contentTypeFor(it.name) != null }
        val localRows = unsupported.map {
            UploadRow(it.itemId, it.name, it.sizeBytes, UploadItemStatus.FAILED, null, UNSUPPORTED)
        }
        val rejected = unsupported.map { it.itemId }.toSet()
        if (supported.size > UploadPlanner.MAX_ITEMS_PER_BATCH) {
            _state.value = State(rows = localRows, rejected = rejected, localRows = localRows, batchError = TOO_MANY)
            return
        }
        if (supported.isEmpty()) {
            _state.value = State(rows = localRows, rejected = rejected, localRows = localRows)
            return
        }
        val serverSession = session.copy(entries = supported)
        _state.value = State(session = serverSession, running = true, rejected = rejected, localRows = localRows)
        sync(serverSession)
    }

    /**
     * Nút "Thử lại": luôn đối chiếu lại với server bằng cùng requestId (server trả đúng lô cũ, không giữ
     * chỗ lần hai), rồi gửi mọi mục server còn PENDING/FAILED. Không dựa vào lỗi cục bộ, vì PUT mất mạng
     * có thể chưa tới server (server vẫn PENDING) hoặc đã lưu xong nhưng mất phản hồi (server STORED).
     */
    suspend fun retryFailed() {
        val session = _state.value.session ?: return
        if (_state.value.running) return
        _state.value = _state.value.copy(running = true, batchError = null)
        sync(session)
    }

    private suspend fun sync(session: UploadSession) {
        if (refreshBatch(session)) {
            sendItems(session)
        }
        repository.quota().let { if (it is LibraryResult.Ok) _state.value = _state.value.copy(quota = it.value) }
        _state.value = _state.value.copy(running = false)
    }

    private suspend fun refreshBatch(session: UploadSession): Boolean {
        return when (val result = repository.reserve(session)) {
            is LibraryResult.Ok -> {
                _state.value = _state.value.copy(
                    rows = mergeLocalRows(UploadPlanner.rowsFrom(result.value)),
                    quota = result.value.quota,
                )
                true
            }
            is LibraryResult.Failure -> {
                // Chưa biết server đã giữ chỗ hay chưa: hiện các mục là chưa xác nhận để người dùng thử lại.
                val rows = _state.value.rows.ifEmpty {
                    UploadPlanner.unconfirmedRows(session, result.error) + _state.value.localRows
                }
                _state.value = _state.value.copy(rows = rows, batchError = result.error)
                false
            }
        }
    }

    private suspend fun sendItems(session: UploadSession) {
        for (row in UploadPlanner.itemsToSend(_state.value.rows, _state.value.rejected)) {
            val entry = session.entries.first { it.itemId == row.itemId }
            val contentType = checkNotNull(contentTypeFor(entry.name))
            update(row.copy(status = UploadItemStatus.UPLOADING, error = null))
            when (val result = repository.uploadItem(session, entry, contentType, source)) {
                is LibraryResult.Ok -> update(
                    row.copy(
                        status = result.value.status,
                        photoId = result.value.photoId,
                        name = result.value.name,
                        error = null,
                    ),
                )
                is LibraryResult.Failure -> {
                    val failed = row.copy(status = UploadItemStatus.FAILED, error = result.error)
                    if (result.error.code == "SOURCE_UNAVAILABLE") _state.value = _state.value.copy(
                        rejected = _state.value.rejected + row.itemId,
                        localRows = _state.value.localRows.filterNot { it.itemId == row.itemId } + failed,
                    )
                    update(failed)
                }
            }
        }
    }

    private fun mergeLocalRows(serverRows: List<UploadRow>): List<UploadRow> {
        val local = _state.value.localRows.associateBy { it.itemId }
        val serverIds = serverRows.map { it.itemId }.toSet()
        return serverRows.map { local[it.itemId] ?: it } + local.values.filterNot { it.itemId in serverIds }
    }

    private fun update(row: UploadRow) {
        _state.value = _state.value.copy(rows = UploadPlanner.replace(_state.value.rows, row))
    }

    private companion object {
        val UNSUPPORTED = ApiError("UNSUPPORTED_MEDIA_TYPE", "Chỉ nhận JPEG/PNG.", false)
        val TOO_MANY = ApiError(
            "INVALID_UPLOAD",
            "Mỗi lần tải tối đa ${UploadPlanner.MAX_ITEMS_PER_BATCH} ảnh JPEG/PNG.",
            false,
        )
    }
}
