package vn.group10.photos.feature.albums

import androidx.compose.runtime.*
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import vn.group10.photos.core.*

class AlbumsViewModel(private val repo: AlbumsRepository = AlbumsRepository()) : ViewModel() {
    var albums by mutableStateOf<List<Album>>(emptyList()); private set
    var album by mutableStateOf<Album?>(null); private set
    var busy by mutableStateOf(false); private set
    var error by mutableStateOf(""); private set
    var form by mutableStateOf(""); private set
    var name by mutableStateOf("")
    var selected by mutableStateOf<Set<String>>(emptySet()); private set
    var hasMore by mutableStateOf(false); private set
    var deleteDialog by mutableStateOf(false)
    var pending by mutableStateOf<AlbumAction?>(null); private set
    private var page = 1

    private fun run(action: suspend () -> Unit) {
        if (busy) return
        busy = true; error = ""
        viewModelScope.launch {
            try { action() }
            catch (e: CancellationException) { throw e }
            catch (e: Exception) { error = e.userMessage() }
            finally { busy = false }
        }
    }
    fun load(more: Boolean = false) = run {
        val result = repo.list(if (more) page + 1 else 1)
        albums = if (more) albums + result.items else result.items
        page = result.page; hasMore = result.hasMore
    }
    fun open(id: String) = run { album = repo.detail(id); form = ""; selected = emptySet() }
    fun morePhotos() = run {
        val old = album ?: return@run
        val extra = repo.detail(old.id, old.page + 1)
        album = extra.copy(photos = old.photos + extra.photos)
    }
    fun clearSelection() { selected = emptySet() }
    fun startForm(value: String) {
        if (busy || pending != null) return
        form = value; name = if (value == "rename") album?.name.orEmpty() else ""; selected = emptySet(); error = ""
    }
    fun select(id: String) {
        if (busy || pending != null) return
        selected = if (id in selected) selected - id else selected + id
    }
    fun back(): Boolean {
        if (busy || pending != null) return true
        return when {
            form.isNotEmpty() -> { form = ""; true }
            album != null -> { album = null; selected = emptySet(); load(); true }
            else -> false
        }
    }
    fun save() {
        if (busy) return
        if (pending != null) { resend(); return }
        val current = album
        val action = when (form) {
            "create" -> AlbumsRepository.create(name, selected.toList())
            "rename" -> current?.let { AlbumsRepository.rename(it.id, name) }
            "add" -> current?.let { AlbumsRepository.photos(it.id, selected.toList(), false) }
            else -> current?.let { AlbumsRepository.photos(it.id, selected.toList(), true) }
        } ?: return
        pending = action; resend()
    }
    fun delete() {
        if (busy || pending != null) return
        val id = album?.id ?: return
        deleteDialog = false; pending = AlbumsRepository.delete(id); resend()
    }
    fun resend() = run {
        val action = pending ?: return@run
        try {
            val result = repo.execute(action)
            pending = null; form = ""; selected = emptySet(); album = result
            if (result == null) { val list = repo.list(); albums = list.items; page = list.page; hasMore = list.hasMore }
        } catch (e: ApiException) {
            if (!e.retryable) pending = null
            throw e
        }
    }
}
