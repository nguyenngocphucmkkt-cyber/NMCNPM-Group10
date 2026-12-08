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
import vn.group10.photos.feature.library.model.SignedUrl
import vn.group10.photos.feature.library.model.UploadSession

/** Màn Thư viện: danh sách ảnh ACTIVE, phân trang, dung lượng. usingFake để UI gắn nhãn dữ liệu giả. */
class LibraryViewModel(private val repository: LibraryRepository, val usingFake: Boolean) : ViewModel() {
    data class UiState(
        val photos: List<Photo> = emptyList(),
        val nextCursor: String? = null,
        val quota: Quota? = null,
        val loading: Boolean = false,
        val error: ApiError? = null,
    )

    private val _state = MutableStateFlow(UiState())
    val state: StateFlow<UiState> = _state.asStateFlow()

    fun refresh() = load(cursor = null)

    suspend fun refreshPending() {
        if (_state.value.loading) return
        val pending = _state.value.photos.filter { photo ->
            listOf(photo.metadataStatus, photo.ocrStatus, photo.embeddingStatus).any {
                it == vn.group10.photos.feature.library.model.ProcessingStatus.PENDING || it == vn.group10.photos.feature.library.model.ProcessingStatus.RUNNING
            }
        }
        pending.forEach { old ->
            val fresh = repository.getPhoto(old.photoId)
            if (fresh is LibraryResult.Ok) _state.value = _state.value.copy(photos = _state.value.photos.map { if (it.photoId == old.photoId) fresh.value else it })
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
            val page = repository.listPhotos(cursor)
            val quota = repository.quota()
            _state.value = when (page) {
                is LibraryResult.Ok -> _state.value.copy(
                    photos = if (cursor == null) page.value.items else _state.value.photos + page.value.items,
                    nextCursor = page.value.nextCursor,
                    quota = (quota as? LibraryResult.Ok)?.value ?: _state.value.quota,
                    loading = false,
                )
                is LibraryResult.Failure -> _state.value.copy(loading = false, error = page.error)
            }
        }
    }
}

/** Màn Tải ảnh: giữ một UploadSession cho tới khi người dùng rời màn, để thử lại cùng mã. */
class UploadViewModel(repository: LibraryRepository, source: UploadSource) : ViewModel() {
    private val coordinator = UploadCoordinator(repository, source)
    val state: StateFlow<UploadCoordinator.State> = coordinator.state

    fun upload(files: List<SelectedFile>) {
        if (files.isEmpty() || coordinator.state.value.running) return
        val session = UploadSession.create(files)
        viewModelScope.launch { coordinator.start(session) }
    }

    fun retryFailed() {
        if (coordinator.state.value.running) return
        viewModelScope.launch { coordinator.retryFailed() }
    }
}

/** Màn Chi tiết ảnh: thông tin + URL có hạn; hết hạn thì xin URL mới theo photoId. */
class PhotoDetailViewModel(private val repository: LibraryRepository, private val photoId: String) : ViewModel() {
    data class UiState(val photo: Photo? = null, val url: SignedUrl? = null, val error: ApiError? = null)

    private val _state = MutableStateFlow(UiState())
    val state: StateFlow<UiState> = _state.asStateFlow()

    suspend fun refreshPending() {
        val current = _state.value.photo ?: return
        val pending = listOf(current.metadataStatus, current.ocrStatus, current.embeddingStatus).any {
            it == vn.group10.photos.feature.library.model.ProcessingStatus.PENDING || it == vn.group10.photos.feature.library.model.ProcessingStatus.RUNNING
        }
        if (pending) when (val result = repository.getPhoto(photoId)) {
            is LibraryResult.Ok -> _state.value = _state.value.copy(photo = result.value)
            is LibraryResult.Failure -> _state.value = _state.value.copy(error = result.error)
        }
    }

    fun load() {
        viewModelScope.launch {
            when (val photo = repository.getPhoto(photoId)) {
                is LibraryResult.Failure -> _state.value = UiState(error = photo.error)
                is LibraryResult.Ok -> {
                    val url = repository.photoUrl(photoId, "original")
                    _state.value = UiState(photo.value, (url as? LibraryResult.Ok)?.value, (url as? LibraryResult.Failure)?.error)
                }
            }
        }
    }
}
