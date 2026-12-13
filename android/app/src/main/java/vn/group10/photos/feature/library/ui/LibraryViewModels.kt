package vn.group10.photos.feature.library.ui

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import vn.group10.photos.feature.library.data.LibraryRepository
import vn.group10.photos.feature.library.data.UploadSource
import vn.group10.photos.feature.library.domain.UploadCoordinator
import vn.group10.photos.feature.library.model.ApiError
import vn.group10.photos.feature.library.model.LibraryResult
import vn.group10.photos.feature.library.model.Photo
import vn.group10.photos.feature.library.model.Quota
import vn.group10.photos.feature.library.model.SelectedFile
import vn.group10.photos.feature.library.model.UploadSession

/** Màn Thư viện: danh sách ảnh ACTIVE, phân trang, dung lượng. usingFake để UI gắn nhãn dữ liệu giả. */
class LibraryViewModel(private val repository: LibraryRepository, val usingFake: Boolean) : ViewModel() {
    data class UiState(
        val photos: List<Photo> = emptyList(),
        val nextCursor: String? = null,
        val collection: String = "all",
        val failedCursor: String? = null,
        val quota: Quota? = null,
        val loading: Boolean = false,
        val error: ApiError? = null,
    )

    private val _state = MutableStateFlow(UiState())
    val state: StateFlow<UiState> = _state.asStateFlow()
    private var pendingOffset = 0
    private var refreshingPending = false

    companion object {
        const val MAX_PENDING_REFRESH = 10
    }

    fun refresh() = load(cursor = null)

    fun select(collection: String) {
        if (_state.value.loading || _state.value.collection == collection) return
        _state.value = UiState(quota = _state.value.quota, collection = collection)
        refresh()
    }

    fun retryPage() = load(_state.value.failedCursor)

    suspend fun refreshPending() {
        if (_state.value.loading || refreshingPending) return
        val pending = _state.value.photos.filter { it.hasPendingAnalysis }
        if (pending.isEmpty()) return
        val start = pendingOffset % pending.size
        val selected = List(minOf(MAX_PENDING_REFRESH, pending.size)) { pending[(start + it) % pending.size] }
        pendingOffset = (start + selected.size) % pending.size
        refreshingPending = true
        try {
            selected.forEach { old ->
                val fresh = repository.getPhoto(old.photoId)
                if (fresh is LibraryResult.Ok) _state.value = _state.value.copy(
                    photos = _state.value.photos.map { if (it.photoId == old.photoId) fresh.value else it },
                )
            }
        } finally {
            refreshingPending = false
        }
    }

    fun loadMore() {
        val cursor = _state.value.nextCursor ?: return
        load(cursor)
    }

    private fun load(cursor: String?) {
        if (_state.value.loading) return
        _state.value = _state.value.copy(loading = true, error = null)
        viewModelScope.launch {
            val page = repository.listPhotos(cursor, collection = _state.value.collection)
            val quota = if (cursor == null && page is LibraryResult.Ok) repository.quota() else null
            _state.value = when (page) {
                is LibraryResult.Ok -> _state.value.copy(
                    photos = if (cursor == null) page.value.items else _state.value.photos + page.value.items,
                    nextCursor = page.value.nextCursor,
                    quota = (quota as? LibraryResult.Ok)?.value ?: _state.value.quota,
                    loading = false,
                )
                is LibraryResult.Failure -> _state.value.copy(loading = false, error = page.error, failedCursor = cursor)
            }
        }
    }
}

/** Giữ lượt tải và mã yêu cầu trong phạm vi phiên đăng nhập, kể cả khi chuyển màn. */
class UploadViewModel(repository: LibraryRepository, source: UploadSource) : ViewModel() {
    private val coordinator = UploadCoordinator(repository, source)
    val state: StateFlow<UploadCoordinator.State> = coordinator.state
    private val _selectionNotice = MutableStateFlow<String?>(null)
    val selectionNotice: StateFlow<String?> = _selectionNotice.asStateFlow()

    private val selected = MutableStateFlow<List<SelectedFile>>(emptyList())
    val selection = selected.asStateFlow()

    fun selectFiles(files: List<SelectedFile>, skippedCount: Int) {
        if (state.value.running) return
        selected.value = (selected.value + files).distinctBy { it.sourceKey }
        _selectionNotice.value = if (skippedCount > 0) "Không đọc được $skippedCount ảnh đã chọn." else null
    }

    fun removeFile(key: String) { selected.value = selected.value.filterNot { it.sourceKey == key } }
    fun clearSelection() { selected.value = emptyList() }
    fun confirmSelection() {
        val files = selected.value
        clearSelection()
        upload(files)
    }

    fun upload(files: List<SelectedFile>, skippedCount: Int = 0) {
        if (coordinator.state.value.running) return
        _selectionNotice.value = if (skippedCount > 0) {
            "Không đọc được thông tin của $skippedCount ảnh. Hãy chọn lại các ảnh đó."
        } else null
        if (files.isEmpty()) return
        val session = UploadSession.create(files)
        viewModelScope.launch { coordinator.start(session) }
    }

    fun retryFailed() {
        if (coordinator.state.value.running) return
        viewModelScope.launch { coordinator.retryFailed() }
    }
}

/** Tải thông tin ảnh; SignedPhoto trên màn hình tự quản lý URL có hạn. */
class PhotoDetailViewModel(private val repository: LibraryRepository, private val photoId: String) : ViewModel() {
    data class UiState(val photo: Photo? = null, val error: ApiError? = null, val refreshError: ApiError? = null,
        val saving: Boolean = false, val deleted: Boolean = false, val deletePending: Boolean = false)

    private val _state = MutableStateFlow(UiState())
    val state: StateFlow<UiState> = _state.asStateFlow()

    private val deleteId = java.util.UUID.randomUUID().toString()

    fun edit(name: String? = null, favorite: Boolean? = null) {
        if (_state.value.saving || _state.value.deletePending) return
        _state.value = _state.value.copy(saving = true, refreshError = null)
        viewModelScope.launch {
            _state.value = when (val result = repository.editPhoto(photoId, name, favorite)) {
                is LibraryResult.Ok -> UiState(photo = result.value)
                is LibraryResult.Failure -> _state.value.copy(saving = false, refreshError = result.error)
            }
        }
    }

    fun delete() {
        if (_state.value.saving) return
        _state.value = _state.value.copy(saving = true, deletePending = true, refreshError = null)
        viewModelScope.launch {
            _state.value = when (val result = repository.deletePhoto(photoId, deleteId)) {
                is LibraryResult.Ok -> UiState(deleted = true)
                is LibraryResult.Failure -> _state.value.copy(saving = false, deletePending = result.error.retryable,
                    refreshError = result.error)
            }
        }
    }

    suspend fun refreshPending() {
        val current = _state.value.photo ?: return
        if (!current.hasPendingAnalysis || _state.value.saving || _state.value.deletePending) return
        val initial = _state.value
        val result = repository.getPhoto(photoId)
        if (_state.value !== initial) return
        when (result) {
            is LibraryResult.Ok -> _state.value = _state.value.copy(photo = result.value, refreshError = null)
            is LibraryResult.Failure -> _state.value = _state.value.copy(refreshError = result.error)
        }
    }

    fun load() {
        viewModelScope.launch {
            when (val photo = repository.getPhoto(photoId)) {
                is LibraryResult.Failure -> _state.value = if (_state.value.photo == null) UiState(error = photo.error)
                    else _state.value.copy(refreshError = photo.error)
                is LibraryResult.Ok -> _state.value = UiState(photo = photo.value)
            }
        }
    }
}
