package vn.group10.photos.core

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.activity.compose.BackHandler
import vn.group10.photos.feature.search.SearchScreen

enum class Destination(val title: String) {
    AUTH("Tài khoản"), LIBRARY("Thư viện"), SEARCH("Tìm kiếm"), ALBUMS("Album"), ASSISTANT("Trợ lý ảnh")
}

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { MaterialTheme { PhotoShell() } }
    }
}

/** Feature owners supply screens; Huy registers them in the composition root. */
@Composable
fun PhotoShell(screens: Map<Destination, @Composable () -> Unit> = emptyMap()) {
    var page by rememberSaveable { mutableStateOf<Destination?>(null) }
    BackHandler(page != null) { page = null }
    Column(Modifier.fillMaxSize().systemBarsPadding().padding(20.dp).verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Text(page?.title ?: "Ảnh cá nhân", style = MaterialTheme.typography.headlineMedium)
        val current = page
        if (current == null) {
            Destination.entries.forEach { destination ->
                OutlinedButton(onClick = { page = destination }, modifier = Modifier.fillMaxWidth()) {
                    Text(destination.title)
                }
            }
        } else {
            val screen = screens[current]
            if (screen != null) screen()
            else if (current == Destination.SEARCH) SearchScreen()
            else Text("Màn hình đang chờ tích hợp.")
            TextButton(onClick = { page = null }) { Text("Về trang chính") }
        }
    }
}
