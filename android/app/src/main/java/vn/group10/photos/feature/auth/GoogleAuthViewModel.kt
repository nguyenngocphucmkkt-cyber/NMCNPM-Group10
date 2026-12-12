package vn.group10.photos.feature.auth

import androidx.compose.runtime.*
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import vn.group10.photos.core.*

class GoogleAuthViewModel(
    private val loginRequest: suspend (String) -> GoogleLoginResult = GoogleRepository()::login,
    private val linkRequest: suspend (String, String) -> GoogleLoginResult = GoogleRepository()::link,
    private val onSignedIn: (Session) -> Unit = { Network.update(it) },
    private val canSignIn: () -> Boolean = { Network.sessions.value == null },
) : ViewModel() {
    var busy by mutableStateOf(false); private set
    var error by mutableStateOf(""); private set
    var challenge by mutableStateOf<GoogleLoginResult.LinkRequired?>(null); private set
    var password by mutableStateOf(""); private set
    val blocksEmail get() = busy || challenge != null

    fun updatePassword(value: String) { if (!busy) { password = value; error = "" } }
    fun cancelLink() { if (!busy) { challenge = null; password = ""; error = "" } }

    fun login(acquireToken: suspend () -> String?) {
        if (busy || challenge != null || !canSignIn()) return
        busy = true; error = ""
        viewModelScope.launch {
            try {
                val token = acquireToken() ?: return@launch
                accept(loginRequest(token))
            } catch (e: CancellationException) { throw e }
            catch (e: Exception) { error = message(e) }
            finally { busy = false }
        }
    }

    fun link() {
        val pending = challenge ?: return
        if (busy || !canSignIn()) return
        if (password.isBlank()) { error = "Vui lòng nhập mật khẩu tài khoản hiện có."; return }
        val submittedPassword = password
        password = ""; busy = true; error = ""
        viewModelScope.launch {
            try { accept(linkRequest(pending.challengeId, submittedPassword)) }
            catch (e: CancellationException) { throw e }
            catch (e: Exception) {
                if (e is ApiException && e.status == 409) challenge = null
                error = message(e)
            } finally { busy = false }
        }
    }

    private fun accept(result: GoogleLoginResult) {
        if (!canSignIn()) { challenge = null; password = ""; return }
        when (result) {
            is GoogleLoginResult.SignedIn -> { challenge = null; password = ""; onSignedIn(result.session) }
            is GoogleLoginResult.LinkRequired -> { challenge = result; password = "" }
        }
    }

    private fun message(e: Exception) = when {
        e is ApiException && e.status == 401 && challenge != null -> "Mật khẩu không đúng."
        e is IllegalStateException -> e.message ?: "Chưa đăng nhập được Google."
        else -> e.userMessage()
    }
}
