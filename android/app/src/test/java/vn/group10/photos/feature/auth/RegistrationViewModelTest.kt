package vn.group10.photos.feature.auth

import java.io.IOException
import kotlinx.coroutines.CompletableDeferred
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.MainDispatcherRule
import vn.group10.photos.core.ApiException

class RegistrationViewModelTest {
    @get:Rule val main = MainDispatcherRule()
    private var now = 1000L
    private val challenge = RegistrationChallenge("challenge", "new@example.com", 301000, 61000)
    private fun model(
        start: suspend (RegistrationForm, String) -> RegistrationChallenge = { _, _ -> challenge },
        resend: suspend (String, String) -> RegistrationChallenge = { _, _ -> challenge.copy(resendAt = now + 60000) },
        verify: suspend (String, String) -> Unit = { _, _ -> },
    ) = RegistrationViewModel(start, resend, verify) { now }

    private fun fill(vm: RegistrationViewModel) {
        vm.update(RegistrationField.NAME, " Thành viên mới ")
        vm.update(RegistrationField.EMAIL, "new@example.com")
        vm.update(RegistrationField.PASSWORD, "ExamplePassword1")
        vm.update(RegistrationField.CONFIRMATION, "ExamplePassword1")
    }

    @Test fun invalidFieldsDoNotCallApi() {
        var called = false
        val vm = model(start = { _, _ -> called = true; challenge })
        vm.start()
        assertFalse(called)
        assertEquals(4, vm.state.errors.size)
        fill(vm)
        vm.update(RegistrationField.CONFIRMATION, "Mismatch1")
        vm.start()
        assertFalse(called)
        assertEquals(setOf(RegistrationField.CONFIRMATION), vm.state.errors.keys)
    }

    @Test fun sentCodeClearsPasswordsAndNormalizesVisibleEmail() {
        val vm = model(start = { form, _ -> assertEquals("Thành viên mới", form.name); challenge })
        fill(vm); vm.start()
        assertEquals(challenge, vm.state.challenge)
        assertEquals("", vm.state.password)
        assertEquals("", vm.state.confirmation)
        assertFalse(vm.state.complete)
    }

    @Test fun lostStartResponseKeepsRequestIdForRetry() {
        val ids = mutableListOf<String>()
        val vm = model(start = { _, id -> ids += id; if (ids.size == 1) throw IOException(); challenge })
        fill(vm); vm.start(); vm.start()
        assertEquals(2, ids.size)
        assertEquals(ids[0], ids[1])
    }

    @Test fun editedInputGetsNewRequestIdAfterNetworkFailure() {
        val ids = mutableListOf<String>()
        val vm = model(start = { _, id -> ids += id; throw IOException() })
        fill(vm); vm.start()
        vm.update(RegistrationField.NAME, "Tên mới"); vm.start()
        assertNotEquals(ids[0], ids[1])
    }

    @Test fun expiredInitialRequestCanRestartWithoutAChallengeResponse() {
        val ids = mutableListOf<String>()
        val vm = model(start = { _, id ->
            ids += id
            when (ids.size) {
                1 -> throw IOException()
                2 -> throw ApiException("REGISTRATION_CODE_EXPIRED", 409, false, "Mã hết hạn.")
                else -> challenge
            }
        })
        fill(vm); vm.start(); vm.start()
        assertTrue(vm.state.restartRequired)
        assertNull(vm.state.challenge)
        vm.start()
        assertEquals(2, ids.size)
        vm.restart(); fill(vm); vm.start()
        assertNotEquals(ids[0], ids[2])
        assertEquals(challenge, vm.state.challenge)
    }

    @Test fun repeatedSubmitWhileWaitingSendsOnce() {
        val gate = CompletableDeferred<RegistrationChallenge>()
        var calls = 0
        val vm = model(start = { _, _ -> calls++; gate.await() })
        fill(vm); vm.start(); vm.start()
        vm.update(RegistrationField.NAME, "Ignored")
        assertEquals(1, calls)
        assertEquals(" Thành viên mới ", vm.state.name)
        gate.complete(challenge)
        assertFalse(vm.state.busy)
    }

    @Test fun existingEmailIsShownAtEmailField() {
        val vm = model(start = { _, _ -> throw ApiException("EMAIL_IN_USE", 409, false, "detail") })
        fill(vm); vm.start()
        assertEquals("Email đã được sử dụng.", vm.state.errors[RegistrationField.EMAIL])
        assertNull(vm.state.challenge)
    }

    @Test fun wrongCodeCanBeCorrectedWithoutLeavingVerification() {
        var calls = 0
        val vm = model(verify = { _, _ -> calls++; if (calls == 1) throw ApiException("REGISTRATION_CODE_INCORRECT", 422, false, "detail") })
        fill(vm); vm.start(); vm.update(RegistrationField.CODE, "123456"); vm.verify()
        assertEquals(challenge, vm.state.challenge)
        assertNotNull(vm.state.errors[RegistrationField.CODE])
        vm.update(RegistrationField.CODE, "654321"); vm.verify()
        assertTrue(vm.state.complete)
        assertEquals("", vm.state.code)
        assertNull(vm.state.challenge)
    }

    @Test fun shortCodeDoesNotCallApi() {
        var called = false
        val vm = model(verify = { _, _ -> called = true })
        fill(vm); vm.start(); vm.update(RegistrationField.CODE, "12abc"); vm.verify()
        assertEquals("12", vm.state.code)
        assertFalse(called)
        assertNotNull(vm.state.errors[RegistrationField.CODE])
    }

    @Test fun expiredChallengeRequiresNewRegistrationAndClearsSecrets() {
        val vm = model(verify = { _, _ -> throw ApiException("REGISTRATION_CODE_EXPIRED", 409, false, "Mã hết hạn.") })
        fill(vm); vm.start(); vm.update(RegistrationField.CODE, "123456"); vm.verify()
        assertTrue(vm.state.restartRequired)
        vm.restart()
        assertNull(vm.state.challenge)
        assertEquals("", vm.state.password)
        assertEquals("", vm.state.code)
        assertEquals("new@example.com", vm.state.email)
    }

    @Test fun resendHonorsCooldownAndReusesIdOnNetworkFailure() {
        val ids = mutableListOf<String>()
        val vm = model(resend = { _, id -> ids += id; if (ids.size == 1) throw IOException(); challenge.copy(resendAt = now + 60000) })
        fill(vm); vm.start(); vm.resend()
        assertTrue(ids.isEmpty())
        now = 62000
        vm.resend(); vm.resend()
        assertEquals(2, ids.size)
        assertEquals(ids[0], ids[1])
        vm.resend()
        assertEquals(2, ids.size)
    }
}
