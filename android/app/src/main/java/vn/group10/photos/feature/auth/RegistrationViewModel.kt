package vn.group10.photos.feature.auth

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.launch
import vn.group10.photos.core.ApiException
import vn.group10.photos.core.newRequestId
import vn.group10.photos.core.userMessage

enum class RegistrationField { NAME, EMAIL, PASSWORD, CONFIRMATION, CODE }

data class RegistrationState(
    val name: String = "", val email: String = "", val password: String = "",
    val confirmation: String = "", val code: String = "",
    val challenge: RegistrationChallenge? = null, val busy: Boolean = false,
    val error: String = "", val errors: Map<RegistrationField, String> = emptyMap(),
    val restartRequired: Boolean = false, val complete: Boolean = false,
)

class RegistrationViewModel(
    private val startRequest: suspend (RegistrationForm, String) -> RegistrationChallenge = RegistrationRepository()::start,
    private val resendRequest: suspend (String, String) -> RegistrationChallenge = RegistrationRepository()::resend,
    private val verifyRequest: suspend (String, String) -> Unit = RegistrationRepository()::verify,
    private val clock: () -> Long = System::currentTimeMillis,
) : ViewModel() {
    var state by mutableStateOf(RegistrationState()); private set
    private var registrationId: String? = null
    private var resendId: String? = null

    fun update(field: RegistrationField, value: String) {
        if (state.busy || state.complete || state.restartRequired) return
        if (state.challenge != null && field != RegistrationField.CODE) return
        state = when (field) {
            RegistrationField.NAME -> state.copy(name = value)
            RegistrationField.EMAIL -> state.copy(email = value)
            RegistrationField.PASSWORD -> state.copy(password = value)
            RegistrationField.CONFIRMATION -> state.copy(confirmation = value)
            RegistrationField.CODE -> state.copy(code = value.filter { it in '0'..'9' }.take(6))
        }.copy(error = "", errors = state.errors - field)
        if (field != RegistrationField.CODE) registrationId = null
    }

    fun start() {
        if (state.busy || state.challenge != null || state.complete || state.restartRequired) return
        val errors = mutableMapOf<RegistrationField, String>()
        val name = state.name.trim()
        val email = state.email.trim()
        if (name.isBlank() || name.length > 100 || name.any { it.code < 32 }) errors[RegistrationField.NAME] = "Tên cần có từ 1 đến 100 ký tự."
        if (email.length > 254 || !Regex("[^@\\s]+@[^@\\s]+\\.[^@\\s]+").matches(email)) errors[RegistrationField.EMAIL] = "Email không hợp lệ."
        if (state.password.length !in 8..1024 || !state.password.any(Char::isUpperCase) ||
            !state.password.any(Char::isLowerCase) || !state.password.any(Char::isDigit)) {
            errors[RegistrationField.PASSWORD] = "Mật khẩu cần ít nhất 8 ký tự, có chữ hoa, chữ thường và số."
        }
        if (state.confirmation != state.password || state.confirmation.isEmpty()) errors[RegistrationField.CONFIRMATION] = "Mật khẩu xác nhận không khớp."
        state = state.copy(errors = errors, error = "")
        if (errors.isNotEmpty()) return
        val form = RegistrationForm(name, email, state.password, state.confirmation)
        val id = registrationId ?: newRequestId().also { registrationId = it }
        state = state.copy(busy = true)
        viewModelScope.launch {
            try {
                val challenge = startRequest(form, id)
                state = state.copy(challenge = challenge, email = challenge.email, password = "", confirmation = "")
            } catch (e: CancellationException) { throw e }
            catch (e: Exception) { failure(e) }
            finally { state = state.copy(busy = false) }
        }
    }

    fun resend() {
        val challenge = state.challenge ?: return
        if (state.busy || state.restartRequired || clock() < challenge.resendAt) return
        val id = resendId ?: newRequestId().also { resendId = it }
        state = state.copy(busy = true, error = "", errors = emptyMap())
        viewModelScope.launch {
            try {
                state = state.copy(challenge = resendRequest(challenge.id, id), code = "")
                resendId = null
            } catch (e: CancellationException) { throw e }
            catch (e: Exception) { failure(e) }
            finally { state = state.copy(busy = false) }
        }
    }

    fun verify() {
        val challenge = state.challenge ?: return
        if (state.busy || state.restartRequired) return
        if (state.code.length != 6) {
            state = state.copy(errors = mapOf(RegistrationField.CODE to "Vui lòng nhập đủ 6 chữ số."))
            return
        }
        val code = state.code
        state = state.copy(busy = true, error = "", errors = emptyMap())
        viewModelScope.launch {
            try {
                verifyRequest(challenge.id, code)
                state = state.copy(complete = true, code = "", challenge = null, password = "", confirmation = "")
            } catch (e: CancellationException) { throw e }
            catch (e: Exception) { failure(e) }
            finally { state = state.copy(busy = false) }
        }
    }

    fun restart() {
        if (state.busy) return
        state = RegistrationState(name = state.name, email = state.email)
        registrationId = null; resendId = null
    }

    fun clear() {
        if (!state.busy) { state = RegistrationState(); registrationId = null; resendId = null }
    }

    private fun failure(error: Exception) {
        if (error is ApiException && error.code == "EMAIL_IN_USE") {
            state = state.copy(errors = mapOf(RegistrationField.EMAIL to "Email đã được sử dụng."),
                error = if (state.challenge != null) "Email đã được sử dụng." else "",
                restartRequired = state.challenge != null)
        } else if (error is ApiException && error.code == "REGISTRATION_CODE_INCORRECT") {
            state = state.copy(errors = mapOf(RegistrationField.CODE to "Mã xác thực không đúng."))
        } else {
            state = state.copy(error = error.userMessage(), restartRequired = error is ApiException && error.code in setOf(
                "REGISTRATION_CODE_INVALID", "REGISTRATION_CODE_EXPIRED", "REGISTRATION_ATTEMPTS_EXCEEDED",
            ))
        }
    }
}
