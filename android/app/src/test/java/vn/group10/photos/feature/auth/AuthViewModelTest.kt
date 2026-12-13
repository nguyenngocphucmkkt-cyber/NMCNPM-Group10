package vn.group10.photos.feature.auth

import java.io.IOException
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.CompletableDeferred
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.MainDispatcherRule
import vn.group10.photos.core.ApiException
import vn.group10.photos.core.Session

class AuthViewModelTest {
    @get:Rule val main = MainDispatcherRule()
    private var signedIn: Session? = null
    private val session = Session("test-session", "test-access", refreshToken = "test-refresh")

    private fun model(request: suspend (String, String) -> Session): AuthViewModel =
        AuthViewModel(request) { signedIn = it }

    private fun fill(vm: AuthViewModel) {
        vm.updateEmail("demo.a@example.com")
        vm.updatePassword("ExamplePassword1")
    }

    @Test fun emptyFieldsAreReportedWithoutSendingLogin() {
        var calls = 0
        val vm = model { _, _ -> calls++; session }
        vm.login()
        assertTrue(vm.missingEmail)
        assertTrue(vm.missingPassword)
        assertFalse(vm.busy)
        assertEquals(0, calls)
        assertNull(signedIn)
    }

    @Test fun missingPasswordDoesNotMarkEmailAsMissing() {
        val vm = model { _, _ -> fail("Login must not be sent"); session }
        vm.updateEmail("demo.a@example.com")
        vm.login()
        assertFalse(vm.missingEmail)
        assertTrue(vm.missingPassword)
    }

    @Test fun editingAFieldClearsOnlyItsMissingMessage() {
        val vm = model { _, _ -> session }
        vm.login()
        vm.updateEmail("demo.a@example.com")
        assertFalse(vm.missingEmail)
        assertTrue(vm.missingPassword)
        vm.updatePassword("ExamplePassword1")
        assertFalse(vm.missingPassword)
    }

    @Test fun successfulLoginClearsPasswordAndPublishesSession() {
        val vm = model { _, _ -> session }
        fill(vm)
        vm.login()
        assertEquals(session, signedIn)
        assertEquals("", vm.password)
        assertEquals("demo.a@example.com", vm.email)
        assertFalse(vm.busy)
        assertEquals("", vm.error)
    }

    @Test fun invalidCredentialsKeepInputAndUseTheGenericMessage() {
        val vm = model { _, _ -> throw ApiException("INVALID_CREDENTIALS", 401, false, "backend detail") }
        fill(vm)
        vm.login()
        assertEquals("Email hoặc mật khẩu không đúng.", vm.error)
        assertEquals("ExamplePassword1", vm.password)
        assertEquals("demo.a@example.com", vm.email)
        assertNull(signedIn)
        assertFalse(vm.busy)
    }

    @Test fun editingCredentialsClearsThePreviousServerError() {
        val vm = model { _, _ -> throw ApiException("INVALID_CREDENTIALS", 401, false, "rejected") }
        fill(vm)
        vm.login()
        vm.updatePassword("CorrectedPassword1")
        assertEquals("", vm.error)
        assertNull(signedIn)
    }

    @Test fun rateLimitHasAnActionableMessage() {
        val vm = model { _, _ -> throw ApiException("RATE_LIMITED", 429, true, "rate limited") }
        fill(vm)
        vm.login()
        assertEquals("Đăng nhập quá nhiều lần. Vui lòng thử lại sau.", vm.error)
        assertNull(signedIn)
    }

    @Test fun lostNetworkKeepsCredentialsAndDoesNotOpenTheApp() {
        val vm = model { _, _ -> throw IOException("connection lost") }
        fill(vm)
        vm.login()
        assertEquals("Mất kết nối. Bạn có thể thử lại.", vm.error)
        assertEquals("ExamplePassword1", vm.password)
        assertFalse(vm.busy)
        assertNull(signedIn)
    }

    @Test fun retryAfterNetworkFailureCanSignIn() {
        var calls = 0
        val vm = model { _, _ -> if (++calls == 1) throw IOException("offline") else session }
        fill(vm)
        vm.login()
        vm.login()
        assertEquals(2, calls)
        assertEquals(session, signedIn)
        assertEquals("", vm.error)
        assertEquals("", vm.password)
    }

    @Test fun repeatedSubmitWhileBusySendsOneRequestAndFreezesCredentials() {
        val response = CompletableDeferred<Session>()
        var calls = 0
        val vm = model { _, _ -> calls++; response.await() }
        fill(vm)
        vm.login()
        assertTrue(vm.busy)
        vm.login()
        vm.updateEmail("other@example.com")
        vm.updatePassword("OtherPassword1")
        assertEquals(1, calls)
        assertEquals("demo.a@example.com", vm.email)
        assertEquals("ExamplePassword1", vm.password)
        response.complete(session)
        assertFalse(vm.busy)
        assertEquals(session, signedIn)
    }

    @Test fun cancellationIsNotShownAsALoginFailure() {
        val vm = model { _, _ -> throw CancellationException("screen cleared") }
        fill(vm)
        vm.login()
        assertFalse(vm.busy)
        assertEquals("", vm.error)
        assertNull(signedIn)
    }
}
