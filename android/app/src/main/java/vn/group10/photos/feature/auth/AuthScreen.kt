package vn.group10.photos.feature.auth

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import androidx.lifecycle.viewmodel.compose.viewModel
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import vn.group10.photos.core.*

class AuthViewModel : ViewModel() {
    var email by mutableStateOf("")
    var password by mutableStateOf("")
    var busy by mutableStateOf(false); private set
    var error by mutableStateOf(""); private set
    var missingEmail by mutableStateOf(false); private set
    var missingPassword by mutableStateOf(false); private set
    fun login() {
        if (busy) return
        error = ""; missingEmail = email.isBlank(); missingPassword = password.isBlank()
        if (missingEmail || missingPassword) return
        busy = true
        viewModelScope.launch {
            try {
                val result = AuthRepository().login(email, password)
                password = ""
                Network.update(result)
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
fun LoginScreen() {
    val vm: AuthViewModel = viewModel()
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
        Text("Đăng nhập để xem và tìm ảnh của bạn.")
        OutlinedTextField(vm.email, { vm.email = it }, label = { Text("Email") }, singleLine = true,
            isError = vm.missingEmail, supportingText = if (vm.missingEmail) ({ Text("Vui lòng nhập email.") }) else null,
            enabled = !vm.busy, keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email), modifier = Modifier.fillMaxWidth())
        OutlinedTextField(vm.password, { vm.password = it }, label = { Text("Mật khẩu") }, singleLine = true,
            isError = vm.missingPassword, supportingText = if (vm.missingPassword) ({ Text("Vui lòng nhập mật khẩu.") }) else null,
            enabled = !vm.busy, visualTransformation = PasswordVisualTransformation(), modifier = Modifier.fillMaxWidth())
        if (vm.error.isNotEmpty()) Text(vm.error, color = MaterialTheme.colorScheme.error)
        Button(onClick = vm::login, enabled = !vm.busy, modifier = Modifier.fillMaxWidth()) { Text(if (vm.busy) "Đang đăng nhập…" else "Đăng nhập") }
    }
}

class AccountViewModel : ViewModel() {
    var name by mutableStateOf(Network.session.value?.displayName.orEmpty()); private set
    var email by mutableStateOf(Network.session.value?.email.orEmpty()); private set
    var error by mutableStateOf(""); private set
    var busy by mutableStateOf(false); private set
    private val scope = Network.session.value?.scope
    private val repo = AuthRepository(ApiTransport())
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
            finally { scope?.let { Network.sessions.replace(it, null) }; busy = false }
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
