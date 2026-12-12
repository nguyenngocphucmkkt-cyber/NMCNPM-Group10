package vn.group10.photos.feature.auth

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ExitToApp
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import vn.group10.photos.core.ApiTransport
import vn.group10.photos.core.Network
import vn.group10.photos.core.SessionState
import vn.group10.photos.core.userMessage
import vn.group10.photos.feature.library.model.Quota
import vn.group10.photos.feature.library.model.formatBytes

data class AccountUiState(
    val name: String = "",
    val email: String = "",
    val quota: Quota? = null,
    val loading: Boolean = false,
    val error: String = "",
    val quotaError: String = "",
    val signingOut: Boolean = false,
)

class AccountViewModel(
    private val repo: AuthRepository = AuthRepository(ApiTransport()),
    private val sessions: SessionState = Network.sessions,
) : ViewModel() {
    private val scope = sessions.value?.scope
    var state by mutableStateOf(AccountUiState(
        name = sessions.value?.displayName.orEmpty(), email = sessions.value?.email.orEmpty(),
    )); private set
    val busy get() = state.signingOut
    private fun currentSession() = scope != null && sessions.value?.scope == scope

    fun load() {
        if (state.loading || busy || !currentSession()) return
        state = state.copy(loading = true, error = "", quotaError = "")
        viewModelScope.launch {
            try {
                try {
                    val me = repo.account()
                    if (!currentSession()) return@launch
                    state = state.copy(name = me.getString("displayName"), email = me.getString("email"))
                } catch (e: CancellationException) { throw e }
                catch (e: Exception) { if (currentSession()) state = state.copy(error = e.userMessage()) }
                if (!currentSession()) return@launch
                try {
                    val quota = repo.quota()
                    if (currentSession()) state = state.copy(quota = quota)
                } catch (e: CancellationException) { throw e }
                catch (e: Exception) { if (currentSession()) state = state.copy(quotaError = e.userMessage()) }
            } finally { state = state.copy(loading = false) }
        }
    }

    fun logout() {
        if (busy) return
        state = state.copy(signingOut = true)
        viewModelScope.launch {
            try { repo.logout() }
            catch (e: CancellationException) { throw e }
            catch (_: Exception) { /* Vẫn kết thúc phiên trên thiết bị khi mất mạng. */ }
            finally { scope?.let { sessions.replace(it, null) }; state = state.copy(signingOut = false) }
        }
    }
}

@Composable
fun AccountScreen(vm: AccountViewModel = viewModel()) {
    LaunchedEffect(Unit) { vm.load() }
    AccountContent(vm.state, vm::load, vm::logout)
}

@Composable
internal fun AccountContent(state: AccountUiState, onRefresh: () -> Unit, onLogout: () -> Unit) {
    AuthScreenSurface {
        Column(
            Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Column(Modifier.widthIn(max = 520.dp).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(24.dp)) {
                Surface(shape = RoundedCornerShape(28.dp), color = Color(0xFF36335E), contentColor = Color.White) {
                    Column(Modifier.fillMaxWidth().padding(24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        Text(state.name.trim().firstOrNull()?.uppercaseChar()?.toString() ?: "•",
                            fontSize = 48.sp, lineHeight = 56.sp, fontWeight = FontWeight.Medium)
                        Text(state.name.ifBlank { "Tài khoản của bạn" }, style = MaterialTheme.typography.headlineSmall)
                        if (state.email.isNotBlank()) Text(state.email, style = MaterialTheme.typography.bodyLarge)
                        else if (state.loading) Text("Đang tải thông tin…")
                    }
                }
                if (state.error.isNotBlank()) AccountError(state.error)
                Column(verticalArrangement = Arrangement.spacedBy(16.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("Dung lượng lưu trữ", modifier = Modifier.weight(1f), style = MaterialTheme.typography.titleLarge)
                        IconButton(onClick = onRefresh, enabled = !state.loading && !state.signingOut) {
                            Icon(Icons.Default.Refresh, contentDescription = "Tải lại thông tin tài khoản")
                        }
                    }
                    val quota = state.quota
                    when {
                        quota != null -> {
                            Text("${formatBytes(quota.usedBytes)} / ${formatBytes(quota.limitBytes)}",
                                style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.SemiBold)
                            LinearProgressIndicator(progress = { quota.usedFraction }, modifier = Modifier.fillMaxWidth().height(8.dp))
                            Text("Còn lại ${formatBytes(quota.availableBytes)}", color = MaterialTheme.colorScheme.onSurfaceVariant)
                            if (quota.reservedBytes > 0) Text("Đang tải lên: ${formatBytes(quota.reservedBytes)}",
                                color = MaterialTheme.colorScheme.onSurfaceVariant)
                            if (state.loading) Text("Đang cập nhật…", style = MaterialTheme.typography.bodySmall)
                        }
                        state.loading -> Row(verticalAlignment = Alignment.CenterVertically) {
                            CircularProgressIndicator(Modifier.size(20.dp), strokeWidth = 2.dp)
                            Spacer(Modifier.width(12.dp))
                            Text("Đang tải dung lượng…")
                        }
                        else -> Text("Chưa tải được dung lượng.", color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    if (state.quotaError.isNotBlank()) AccountError(state.quotaError)
                }
                if (state.error.isNotBlank() || state.quotaError.isNotBlank()) {
                    OutlinedButton(onClick = onRefresh, enabled = !state.loading && !state.signingOut,
                        modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(24.dp)) { Text("Tải lại thông tin") }
                }
                OutlinedButton(
                    onClick = onLogout, enabled = !state.signingOut,
                    modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp),
                    shape = RoundedCornerShape(28.dp), border = BorderStroke(1.dp, MaterialTheme.colorScheme.outline),
                ) {
                    Icon(Icons.AutoMirrored.Filled.ExitToApp, contentDescription = null)
                    Spacer(Modifier.width(10.dp))
                    Text(if (state.signingOut) "Đang đăng xuất…" else "Đăng xuất", fontSize = 16.sp)
                }
            }
        }
    }
}

@Composable
private fun AccountError(message: String) {
    Text(message, color = MaterialTheme.colorScheme.error,
        modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
}
