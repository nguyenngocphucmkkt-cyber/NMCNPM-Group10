package vn.group10.photos.feature.auth

import androidx.compose.foundation.layout.*
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.res.painterResource
import vn.group10.photos.R
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Email
import androidx.compose.material.icons.filled.Lock
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusDirection
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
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
fun LoginScreen(vm: AuthViewModel = viewModel(), google: GoogleAuthViewModel = viewModel(),
    acquireGoogleToken: (suspend () -> String?)? = null) {
    var registering by remember { mutableStateOf(false) }
    var registrationComplete by remember { mutableStateOf(false) }
    if (registering) {
        val registration: RegistrationViewModel = viewModel(key = "registration")
        RegistrationScreen(registration,
            onBack = { registration.clear(); registering = false },
            onComplete = { email ->
                vm.updateEmail(email); vm.updatePassword("")
                registration.clear(); registering = false; registrationComplete = true
            })
        return
    }
    val focus = LocalFocusManager.current
    val context = LocalContext.current
    DisposableEffect(vm) { onDispose { vm.updatePassword("") } }
    var showPassword by remember { mutableStateOf(false) }
    fun submit() { if (!google.blocksEmail) { focus.clearFocus(); vm.login() } }
    google.challenge?.let { pending ->
        AlertDialog(onDismissRequest = google::cancelLink,
            title = { Text("Liên kết tài khoản Google") },
            text = {
                Column {
                    Text("${pending.maskedEmail} đã có tài khoản. Nhập mật khẩu của tài khoản đó để liên kết Google.")
                    OutlinedTextField(google.password, google::updatePassword, label = { Text("Mật khẩu tài khoản hiện có") },
                        singleLine = true, enabled = !google.busy, visualTransformation = PasswordVisualTransformation(),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password, imeAction = ImeAction.Done),
                        keyboardActions = KeyboardActions(onDone = { google.link() }))
                    if (google.error.isNotBlank()) Text(google.error, color = MaterialTheme.colorScheme.error)
                }
            },
            confirmButton = { TextButton(onClick = google::link, enabled = !google.busy) { Text("Liên kết và đăng nhập") } },
            dismissButton = { TextButton(onClick = google::cancelLink, enabled = !google.busy) { Text("Hủy") } })
    }
    AuthScreenSurface {
        Column(
            Modifier.fillMaxSize().imePadding().verticalScroll(rememberScrollState()).padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Column(Modifier.widthIn(max = 520.dp).fillMaxWidth()) {
                Spacer(Modifier.height(16.dp))
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Surface(shape = RoundedCornerShape(14.dp), color = MaterialTheme.colorScheme.surface) {
                        Icon(painterResource(R.drawable.nav_library), null, Modifier.padding(10.dp).size(21.dp), tint = MaterialTheme.colorScheme.primary)
                    }
                    Text("Thư viện ảnh", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.SemiBold)
                }
                Spacer(Modifier.height(36.dp))
                Text("Lưu giữ điều", fontSize = 32.sp, lineHeight = 40.sp, fontWeight = FontWeight.SemiBold)
                Text("bạn muốn nhớ.", fontSize = 32.sp, lineHeight = 40.sp, fontWeight = FontWeight.SemiBold,
                    color = MaterialTheme.colorScheme.primary)
                Spacer(Modifier.height(28.dp))
                AuthCard {
                    Text("Đăng nhập", style = MaterialTheme.typography.headlineSmall, modifier = Modifier.clearAndSetSemantics { heading() })
                    if (registrationComplete) Text("Tài khoản đã được tạo. Bạn có thể đăng nhập.")
                    OutlinedTextField(
                        value = vm.email, onValueChange = vm::updateEmail,
                        label = { Text("Email") }, singleLine = true,
                        leadingIcon = { Icon(Icons.Default.Email, contentDescription = null) },
                        isError = vm.missingEmail,
                        supportingText = if (vm.missingEmail) ({ Text("Vui lòng nhập email.") }) else null,
                        enabled = !vm.busy && !google.blocksEmail, shape = RoundedCornerShape(20.dp),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email, imeAction = ImeAction.Next),
                        keyboardActions = KeyboardActions(onNext = { focus.moveFocus(FocusDirection.Down) }),
                        modifier = Modifier.fillMaxWidth(),
                    )
                    OutlinedTextField(
                        value = vm.password, onValueChange = vm::updatePassword,
                        label = { Text("Mật khẩu") }, singleLine = true,
                        leadingIcon = { Icon(Icons.Default.Lock, contentDescription = null) },
                        trailingIcon = {
                            TextButton(onClick = { showPassword = !showPassword }, enabled = !vm.busy && !google.blocksEmail,
                                modifier = Modifier.semantics {
                                    contentDescription = if (showPassword) "Ẩn mật khẩu" else "Hiện mật khẩu"
                                }) { Text(if (showPassword) "Ẩn" else "Hiện") }
                        },
                        isError = vm.missingPassword,
                        supportingText = if (vm.missingPassword) ({ Text("Vui lòng nhập mật khẩu.") }) else null,
                        enabled = !vm.busy && !google.blocksEmail, shape = RoundedCornerShape(20.dp),
                        visualTransformation = if (showPassword) VisualTransformation.None else PasswordVisualTransformation(),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password, imeAction = ImeAction.Done),
                        keyboardActions = KeyboardActions(onDone = { submit() }),
                        modifier = Modifier.fillMaxWidth(),
                    )
                    if (vm.error.isNotEmpty()) Text(vm.error, color = MaterialTheme.colorScheme.error,
                        modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
                    AuthPrimaryButton(if (vm.busy) "Đang đăng nhập…" else "Đăng nhập", vm.busy, enabled = !google.blocksEmail, onClick = ::submit)
                    FilledTonalButton(onClick = { registering = true; registrationComplete = false },
                        modifier = Modifier.fillMaxWidth(), enabled = !vm.busy && !google.blocksEmail) { Text("Tạo tài khoản") }
                    FilledTonalButton(onClick = {
                        focus.clearFocus()
                        google.login(acquireGoogleToken ?: { requestGoogleIdToken(context) })
                    }, enabled = !vm.busy && !google.blocksEmail, modifier = Modifier.fillMaxWidth()) {
                        Text(if (google.busy) "Đang kết nối Google…" else "Tiếp tục với Google")
                    }
                    if (google.error.isNotBlank() && google.challenge == null) Text(google.error,
                        color = MaterialTheme.colorScheme.error, modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
                }
                Spacer(Modifier.height(24.dp))
            }
        }
    }
}
