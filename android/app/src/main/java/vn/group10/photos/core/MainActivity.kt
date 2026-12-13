package vn.group10.photos.core

import android.os.Bundle
import androidx.compose.foundation.background
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import vn.group10.photos.R
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.*
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.Send
import androidx.compose.material.icons.filled.AccountCircle
import androidx.compose.material.icons.filled.List
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.saveable.rememberSaveableStateHolder
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.style.TextOverflow
import androidx.lifecycle.ViewModel
import androidx.lifecycle.ViewModelStore
import androidx.lifecycle.ViewModelStoreOwner
import androidx.lifecycle.viewmodel.compose.LocalViewModelStoreOwner
import androidx.lifecycle.viewmodel.compose.viewModel
import vn.group10.photos.feature.albums.AlbumsScreen
import vn.group10.photos.feature.albums.AlbumsViewModel
import vn.group10.photos.feature.assistant.AssistantScreen
import vn.group10.photos.feature.assistant.AssistantViewModel
import vn.group10.photos.feature.auth.AccountScreen
import vn.group10.photos.feature.auth.LoginScreen
import vn.group10.photos.feature.library.LibraryFeature
import vn.group10.photos.feature.library.data.ContentUriUploadSource
import vn.group10.photos.feature.library.ui.*
import vn.group10.photos.feature.search.SearchScreen

// Keep the full assistant title for the app bar and a short label for the bottom bar.
enum class Destination(val title: String, val label: String = title) {
    LIBRARY("Thư viện"), SEARCH("Tìm kiếm"), ALBUMS("Album"), ASSISTANT("Trợ lý ảnh", "Trợ lý"), AUTH("Tài khoản")
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent { PhotoTheme { PhotoShell() } }
    }
}

class SessionModels : ViewModel() {
    private var sessionScope: String? = null
    private var owner: ViewModelStoreOwner? = null
    fun owner(scope: String): ViewModelStoreOwner {
        if (scope != sessionScope || owner == null) {
            owner?.viewModelStore?.clear()
            sessionScope = scope
            owner = object : ViewModelStoreOwner { override val viewModelStore = ViewModelStore() }
        }
        return owner!!
    }
    override fun onCleared() { owner?.viewModelStore?.clear() }
}

@Composable
fun PhotoShell(screens: Map<Destination, @Composable () -> Unit> = emptyMap()) {
    val session by Network.session.collectAsState()
    val models: SessionModels = viewModel()
    val owner = models.owner(session?.scope?.toString() ?: "guest")
    CompositionLocalProvider(LocalViewModelStoreOwner provides owner) {
        key(session?.scope) { SessionShell(session != null, screens) }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun SessionShell(signedIn: Boolean, screens: Map<Destination, @Composable () -> Unit>) {
    var tab by rememberSaveable { mutableStateOf(Destination.LIBRARY) }
    var photo by rememberSaveable { mutableStateOf<String?>(null) }
    var upload by rememberSaveable { mutableStateOf(false) }
    var libraryNeedsRefresh by rememberSaveable { mutableStateOf(false) }
    val tabStates = rememberSaveableStateHolder()
    val context = LocalContext.current
    val feature = remember { LibraryFeature.live(Network.client, Network.baseUrl) }
    val library: LibraryViewModel = viewModel(factory = modelFactory { feature.libraryViewModel() })
    val albums: AlbumsViewModel = viewModel()
    val assistant: AssistantViewModel = viewModel()
    LaunchedEffect(tab, photo, upload) {
        if (tab == Destination.LIBRARY && photo == null && !upload && libraryNeedsRefresh) {
            library.refresh()
            libraryNeedsRefresh = false
        }
    }
    val albumChild = tab == Destination.ALBUMS && (albums.form.isNotEmpty() || albums.album != null)
    val canGoBack = signedIn && (photo != null || upload || albumChild || tab != Destination.LIBRARY)
    fun back() {
        when {
            photo != null -> { photo = null; library.refresh() }
            upload -> { upload = false; library.refresh() }
            albumChild && !albums.busy && albums.pending == null -> albums.back()
            else -> tab = Destination.LIBRARY
        }
    }
    BackHandler(canGoBack) { back() }
    val title = when {
        !signedIn -> "Ảnh cá nhân"
        photo != null -> "Chi tiết ảnh"
        upload -> "Tải ảnh"
        tab == Destination.ALBUMS && albums.form.isNotEmpty() -> when (albums.form) {
            "create" -> "Tạo album"; "rename" -> "Đổi tên album"; else -> "Thêm ảnh vào album"
        }
        tab == Destination.ALBUMS && albums.album != null -> albums.album!!.name
        else -> tab.title
    }
    val dark = isSystemInDarkTheme()
    Scaffold(
        containerColor = Color.Transparent,
        modifier = Modifier.fillMaxSize().photoBackdrop().imePadding(),
        topBar = {
            if (signedIn) TopAppBar(colors = TopAppBarDefaults.topAppBarColors(containerColor = Color.Transparent), title = { Text(title, maxLines = 1, overflow = TextOverflow.Ellipsis) }, navigationIcon = {
                if (canGoBack) IconButton(onClick = { back() }) {
                    Icon(Icons.AutoMirrored.Filled.ArrowBack, contentDescription = "Quay lại")
                }
            }, actions = {
                if (signedIn && tab == Destination.LIBRARY && photo == null && !upload) {
                    TextButton(onClick = { tab = Destination.AUTH }) {
                        Icon(Icons.Filled.AccountCircle, contentDescription = null)
                        Text("Tài khoản")
                    }
                }
                if (signedIn && tab == Destination.ASSISTANT && photo == null && !upload) {
                    TextButton(onClick = assistant::newConversation,
                        enabled = !assistant.busy && assistant.pending == null && assistant.execution?.status != "RUNNING") {
                        Text("Cuộc trò chuyện mới")
                    }
                }
            })
        },
        bottomBar = {
            if (signedIn) NavigationBar(Modifier.testTag("bottom-navigation"), containerColor = if (dark) MaterialTheme.colorScheme.surface else Color.White) {
                listOf(Destination.LIBRARY, Destination.ALBUMS, Destination.SEARCH, Destination.ASSISTANT).forEach { destination ->
                    NavigationBarItem(selected = tab == destination,
                        onClick = {
                            if (upload) libraryNeedsRefresh = true
                            tab = destination; photo = null; upload = false
                        },
                        icon = { Icon(painterResource(when (destination) {
                            Destination.LIBRARY -> R.drawable.nav_library
                            Destination.ALBUMS -> R.drawable.nav_albums
                            Destination.SEARCH -> R.drawable.nav_search
                            Destination.ASSISTANT -> R.drawable.nav_assistant
                            Destination.AUTH -> error("Account is opened from the library header")
                        }), contentDescription = null) },
                        colors = NavigationBarItemDefaults.colors(indicatorColor = MaterialTheme.colorScheme.primaryContainer,
                            selectedIconColor = MaterialTheme.colorScheme.primary),
                        label = { Text(destination.label, maxLines = 1, softWrap = false) })
                }
            }
        },
    ) { padding ->
        Box(Modifier.fillMaxSize().padding(padding).consumeWindowInsets(padding)) {
            when {
                !signedIn -> LoginScreen()
                photo != null -> {
                    val id = photo!!
                    val vm: PhotoDetailViewModel = viewModel(key = "photo-$id", factory = modelFactory { feature.photoDetailViewModel(id) })
                    PhotoDetailScreen(vm) { photo = null; library.refresh() }
                }
                upload -> {
                    val vm: UploadViewModel = viewModel(factory = modelFactory { feature.uploadViewModel(context.contentResolver) })
                    val source = remember { ContentUriUploadSource(context.contentResolver) }
                    UploadScreen(vm, source::describe) { upload = false; library.refresh() }
                }
                else -> tabStates.SaveableStateProvider(tab.name) {
                    val custom = screens[tab]
                    if (custom != null) custom()
                    else when (tab) {
                        Destination.LIBRARY -> LibraryScreen(library, { photo = it }, { upload = true }, thumbnail = { item ->
                            key(item.thumbnailAvailable) { SignedPhoto(item.photoId, Modifier.fillMaxWidth().aspectRatio(1f), description = item.name) }
                        })
                        Destination.SEARCH -> SearchScreen(openPhoto = { photo = it })
                        Destination.ALBUMS -> AlbumsScreen(openPhoto = { photo = it }, vm = albums)
                        Destination.ASSISTANT -> AssistantScreen({ photo = it }) { albums.open(it); tab = Destination.ALBUMS }
                        Destination.AUTH -> AccountScreen()
                    }
                }
            }
        }
    }
}
