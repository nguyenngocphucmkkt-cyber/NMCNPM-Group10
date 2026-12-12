package vn.group10.photos.feature.auth

import kotlinx.coroutines.CompletableDeferred
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.MainDispatcherRule
import vn.group10.photos.core.ApiException
import vn.group10.photos.core.Session

class GoogleAuthViewModelTest {
    @get:Rule val main = MainDispatcherRule()
    private val session = Session("fixture-session", "fixture-access", refreshToken = "fixture-refresh")
    private val pending = GoogleLoginResult.LinkRequired("00000000-0000-4000-8000-000000000401", "a***@example.com", "2026-12-12T00:00:00+07:00")
    private var signedIn: Session? = null

    private fun model(
        login: suspend (String) -> GoogleLoginResult = { GoogleLoginResult.SignedIn(session) },
        link: suspend (String, String) -> GoogleLoginResult = { _, _ -> GoogleLoginResult.SignedIn(session) },
        canSignIn: () -> Boolean = { true },
    ) = GoogleAuthViewModel(login, link, { signedIn = it }, canSignIn)

    @Test fun cancelledPickerDoesNotCallBackend() {
        val vm = model(login = { fail("Must not send proof"); pending })
        vm.login { null }
        assertFalse(vm.busy); assertEquals("", vm.error); assertNull(signedIn)
    }

    @Test fun validProofPublishesApplicationSession() {
        val vm = model(login = { assertEquals("fixture-id-token", it); GoogleLoginResult.SignedIn(session) })
        vm.login { "fixture-id-token" }
        assertEquals(session, signedIn); assertFalse(vm.busy)
    }

    @Test fun emailCollisionWaitsForPasswordAndCancelDoesNotLink() {
        var links = 0
        val vm = model(login = { pending }, link = { _, _ -> links++; GoogleLoginResult.SignedIn(session) })
        vm.login { "fixture-id-token" }
        assertNull(signedIn); assertEquals(pending, vm.challenge); assertTrue(vm.blocksEmail)
        vm.updatePassword("SensitivePassword1")
        vm.cancelLink()
        assertNull(vm.challenge); assertEquals("", vm.password); assertEquals(0, links); assertFalse(vm.blocksEmail)
    }

    @Test fun linkRequiresPasswordAndClearsItAfterSuccess() {
        val vm = model(login = { pending }, link = { id, pwd ->
            assertEquals(pending.challengeId, id); assertEquals("ExistingPassword1", pwd)
            GoogleLoginResult.SignedIn(session)
        })
        vm.login { "fixture-id-token" }; vm.link()
        assertTrue(vm.error.isNotEmpty()); assertNull(signedIn)
        vm.updatePassword("ExistingPassword1"); vm.link()
        assertEquals(session, signedIn); assertNull(vm.challenge); assertEquals("", vm.password)
    }

    @Test fun wrongPasswordKeepsChallengeAndClearsPassword() {
        val vm = model(login = { pending }, link = { _, _ -> throw ApiException("INVALID_CREDENTIALS", 401, false, "rejected") })
        vm.login { "fixture-id-token" }; vm.updatePassword("WrongPassword1"); vm.link()
        assertEquals("Mật khẩu không đúng.", vm.error); assertEquals(pending, vm.challenge)
        assertEquals("", vm.password); assertNull(signedIn)
    }

    @Test fun expiredChallengeReturnsToGoogleButton() {
        val vm = model(login = { pending }, link = { _, _ -> throw ApiException("LINK_CHALLENGE_EXPIRED", 409, false, "Hết hạn. Đăng nhập Google lại.") })
        vm.login { "fixture-id-token" }; vm.updatePassword("ExistingPassword1"); vm.link()
        assertNull(vm.challenge); assertFalse(vm.blocksEmail); assertTrue(vm.error.contains("Hết hạn")); assertNull(signedIn)
    }

    @Test fun doubleTapDuringPickerSendsOneProof() {
        var calls = 0
        val token = CompletableDeferred<String?>()
        val vm = model(login = { calls++; GoogleLoginResult.SignedIn(session) })
        vm.login { token.await() }; vm.login { "another" }
        assertTrue(vm.busy); assertEquals(0, calls)
        token.complete("fixture-id-token")
        assertEquals(1, calls); assertEquals(session, signedIn)
    }

    @Test fun lateResponseCannotReplaceAnotherSession() {
        var guest = true
        val result = CompletableDeferred<GoogleLoginResult>()
        val vm = model(login = { result.await() }, canSignIn = { guest })
        vm.login { "fixture-id-token" }; guest = false
        result.complete(GoogleLoginResult.SignedIn(session))
        assertNull(signedIn); assertNull(vm.challenge); assertFalse(vm.busy)
    }
}
