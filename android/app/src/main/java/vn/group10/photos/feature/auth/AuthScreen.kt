package vn.group10.photos.feature.auth

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusDirection
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import vn.group10.photos.core.*

class AuthViewModel(
    private val loginRequest: suspend (String, String) -> Session = AuthRepository()::login,
    private val onSignedIn: (Session) -> Unit = { Network.update(it) },
) : ViewModel() {
    var email by mutableStateOf("")
        private set
    var password by mutableStateOf("")
        private set
    var busy by mutableStateOf(false); private set
    var error by mutableStateOf(""); private set
    var missingEmail by mutableStateOf(false); private set
    var missingPassword by mutableStateOf(false); private set

    fun updateEmail(value: String) {
        if (busy) return
        email = value
        missingEmail = false
        error = ""
    }

    fun updatePassword(value: String) {
        if (busy) return
        password = value
        missingPassword = false
        error = ""
    }

    fun login() {
        if (busy) return
        error = ""; missingEmail = email.isBlank(); missingPassword = password.isBlank()
        if (missingEmail || missingPassword) return
        val submittedEmail = email
        val submittedPassword = password
        busy = true
        viewModelScope.launch {
            try {
                val result = loginRequest(submittedEmail, submittedPassword)
                password = ""
                onSignedIn(result)
            } catch (e: CancellationException) { throw e }
            catch (e: Exception) {
                error = when {
                    e is ApiException && e.status == 401 -> "Email hoặc mật khẩu không đúng."
                    e is ApiException && e.status == 429 -> "Đăng nhập quá nhiều lần. Vui lòng thử lại sau."
                    else -> e.userMessage()
                }
            } finally { busy = false }
        }
    }
}

@Composable
fun LoginScreen(vm: AuthViewModel = viewModel()) {
    val focus = LocalFocusManager.current
    fun submit() { focus.clearFocus(); vm.login() }
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Text("Đăng nhập để xem và tìm ảnh của bạn.")
        OutlinedTextField(vm.email, vm::updateEmail, label = { Text("Email") }, singleLine = true,
            isError = vm.missingEmail, supportingText = if (vm.missingEmail) ({ Text("Vui lòng nhập email.") }) else null,
            enabled = !vm.busy, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email, imeAction = ImeAction.Next),
            keyboardActions = KeyboardActions(onNext = { focus.moveFocus(FocusDirection.Down) }), modifier = Modifier.fillMaxWidth())
        OutlinedTextField(vm.password, vm::updatePassword, label = { Text("Mật khẩu") }, singleLine = true,
            isError = vm.missingPassword, supportingText = if (vm.missingPassword) ({ Text("Vui lòng nhập mật khẩu.") }) else null,
            enabled = !vm.busy, visualTransformation = PasswordVisualTransformation(),
            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password, imeAction = ImeAction.Done),
            keyboardActions = KeyboardActions(onDone = { submit() }), modifier = Modifier.fillMaxWidth())
        if (vm.error.isNotEmpty()) Text(vm.error, color = MaterialTheme.colorScheme.error)
        Button(onClick = ::submit, enabled = !vm.busy, modifier = Modifier.fillMaxWidth()) { Text(if (vm.busy) "Đang đăng nhập…" else "Đăng nhập") }
    }
}

class AccountViewModel(
    private val repo: AuthRepository = AuthRepository(ApiTransport()),
    private val sessions: SessionState = Network.sessions,
) : ViewModel() {
    var name by mutableStateOf(sessions.value?.displayName.orEmpty()); private set
    var email by mutableStateOf(sessions.value?.email.orEmpty()); private set
    var error by mutableStateOf(""); private set
    var busy by mutableStateOf(false); private set
    private val scope = sessions.value?.scope
    fun load() = viewModelScope.launch {
        error = ""
        try { val me = repo.account(); name = me.getString("displayName"); email = me.getString("email") }
        catch (e: CancellationException) { throw e }
        catch (e: Exception) { error = e.userMessage() }
    }
    fun logout() {
        if (busy) return
        busy = true
        viewModelScope.launch {
            try { repo.logout() }
            catch (e: CancellationException) { throw e }
            catch (_: Exception) { /* Local logout must also work without a connection. */ }
            finally { scope?.let { sessions.replace(it, null) }; busy = false }
        }
    }
}

@Composable
fun AccountScreen() {
    val vm: AccountViewModel = viewModel()
    LaunchedEffect(Unit) { vm.load() }
    Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Text(vm.name.ifBlank { "Tài khoản của bạn" }, style = MaterialTheme.typography.titleLarge)
        Text(vm.email)
        if (vm.error.isNotBlank()) { Text(vm.error); TextButton(onClick = { vm.load() }) { Text("Tải lại") } }
        Button(onClick = vm::logout, enabled = !vm.busy) { Text(if (vm.busy) "Đang đăng xuất…" else "Đăng xuất") }
    }
}
