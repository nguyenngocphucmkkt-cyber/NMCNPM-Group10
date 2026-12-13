package vn.group10.photos.feature.auth

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.delay

@Composable
internal fun RegistrationScreen(vm: RegistrationViewModel, onBack: () -> Unit, onComplete: (String) -> Unit) {
    val state = vm.state
    BackHandler { if (!state.busy) onBack() }
    LaunchedEffect(state.complete) { if (state.complete) onComplete(state.email) }
    var now by remember { mutableLongStateOf(System.currentTimeMillis()) }
    LaunchedEffect(state.challenge?.resendAt) {
        do { now = System.currentTimeMillis(); delay(1000) }
        while (now < (state.challenge?.resendAt ?: 0L))
    }
    val seconds = (((state.challenge?.resendAt ?: 0L) - now + 999) / 1000).coerceAtLeast(0)
    AuthScreenSurface {
        Column(Modifier.fillMaxSize().imePadding().verticalScroll(rememberScrollState()).padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally) {
            Column(Modifier.widthIn(max = 520.dp).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(20.dp)) {
                TextButton(onClick = onBack, enabled = !state.busy) { Text("Về đăng nhập") }
                Text(if (state.challenge == null) "Tạo tài khoản" else "Xác minh email", style = MaterialTheme.typography.headlineMedium)
                AuthCard {
                    if (state.challenge == null) {
                        RegistrationInput("Tên hiển thị", state.name, RegistrationField.NAME, vm)
                        RegistrationInput("Email", state.email, RegistrationField.EMAIL, vm, KeyboardType.Email)
                        RegistrationInput("Mật khẩu", state.password, RegistrationField.PASSWORD, vm, KeyboardType.Password)
                        RegistrationInput("Xác nhận mật khẩu", state.confirmation, RegistrationField.CONFIRMATION, vm, KeyboardType.Password)
                        Text("Mật khẩu cần ít nhất 8 ký tự, có chữ hoa, chữ thường và số.", style = MaterialTheme.typography.bodySmall)
                        if (!state.restartRequired) AuthPrimaryButton(if (state.busy) "Đang gửi mã…" else "Gửi mã xác thực", state.busy, vm::start)
                    } else {
                        Text("Nhập mã 6 chữ số đã gửi đến ${state.email}. Mã có hiệu lực 5 phút.")
                        RegistrationInput("Mã xác thực", state.code, RegistrationField.CODE, vm, KeyboardType.NumberPassword)
                        if (!state.restartRequired) {
                            AuthPrimaryButton(if (state.busy) "Đang xác minh…" else "Xác nhận mã", state.busy, vm::verify)
                            TextButton(onClick = vm::resend, enabled = !state.busy && seconds == 0L) {
                                Text(if (seconds > 0) "Gửi lại mã sau ${seconds}s" else "Gửi lại mã")
                            }
                        }
                    }
                    if (state.restartRequired) OutlinedButton(onClick = vm::restart, enabled = !state.busy) { Text("Đăng ký lại") }
                    if (state.error.isNotBlank()) Text(state.error, color = MaterialTheme.colorScheme.error,
                        modifier = Modifier.semantics { liveRegion = LiveRegionMode.Polite })
                }
            }
        }
    }
}

@Composable
private fun RegistrationInput(label: String, value: String, field: RegistrationField, vm: RegistrationViewModel,
                              keyboard: KeyboardType = KeyboardType.Text) {
    val error = vm.state.errors[field]
    val password = keyboard == KeyboardType.Password
    OutlinedTextField(value, { vm.update(field, it) }, label = { Text(label) }, singleLine = true,
        enabled = !vm.state.busy && !vm.state.restartRequired, isError = error != null,
        supportingText = error?.let { { Text(it) } },
        visualTransformation = if (password) PasswordVisualTransformation() else androidx.compose.ui.text.input.VisualTransformation.None,
        keyboardOptions = KeyboardOptions(keyboardType = keyboard), modifier = Modifier.fillMaxWidth())
}
