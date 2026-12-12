package vn.group10.photos.feature.auth

import androidx.activity.compose.setContent
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.core.ApiException
import vn.group10.photos.core.MainActivity
import vn.group10.photos.core.Network
import vn.group10.photos.core.PhotoTheme

class RegistrationScreenTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()
    private lateinit var vm: RegistrationViewModel
    private var completedEmail = ""
    private var returned = false
    @After fun clear() { Network.update(null) }

    private fun screen(
        start: suspend (RegistrationForm, String) -> RegistrationChallenge = { _, _ -> RegistrationChallenge("fixture", "new@example.com", System.currentTimeMillis() + 300000, System.currentTimeMillis() + 60000) },
        verify: suspend (String, String) -> Unit = { _, _ -> },
    ) {
        ui.runOnUiThread {
            Network.update(null)
            vm = RegistrationViewModel(startRequest = start, verifyRequest = verify)
            ui.activity.setContent { PhotoTheme {
                RegistrationScreen(vm, onBack = { returned = true }, onComplete = { completedEmail = it })
            } }
        }
    }

    private fun fill() {
        for ((label, value) in listOf("Tên hiển thị" to "Thành viên", "Email" to "new@example.com",
            "Mật khẩu" to "ExamplePassword1", "Xác nhận mật khẩu" to "ExamplePassword1")) {
            ui.onNodeWithText(label).performScrollTo().performTextInput(value)
        }
        ui.onNodeWithText("Gửi mã xác thực", substring = false).performScrollTo().performClick()
    }

    @Test fun missingFieldsAreExplainedBeforeSending() {
        screen()
        ui.onNodeWithText("Gửi mã xác thực", substring = false).performScrollTo().performClick()
        ui.onNodeWithText("Email không hợp lệ.").assertExists()
        assertNull(vm.state.challenge)
    }

    @Test fun formMovesToCodeAndClearsPasswords() {
        screen(); fill()
        ui.onNodeWithText("Xác minh email", substring = false).assertExists()
        ui.onNodeWithText("Mã xác thực", substring = false).assertExists()
        ui.onNodeWithText("Gửi lại mã sau", substring = true).assertIsNotEnabled()
        assertEquals("", vm.state.password)
        assertEquals("", vm.state.confirmation)
    }

    @Test fun incorrectCodeStaysOnVerificationScreen() {
        screen { _, _ -> throw ApiException("REGISTRATION_CODE_INCORRECT", 422, false, "Sai mã") }
        fill()
        ui.onNodeWithText("Mã xác thực", substring = false).performScrollTo().performTextInput("123456")
        ui.onNodeWithText("Xác nhận mã", substring = false).performScrollTo().performClick()
        ui.waitUntil(5000) { vm.state.errors.isNotEmpty() }
        ui.onNodeWithText("Mã xác thực không đúng.").assertExists()
        assertEquals("", completedEmail)
    }

    @Test fun correctCodeCompletesWithoutSigningIn() {
        screen(); fill()
        ui.onNodeWithText("Mã xác thực", substring = false).performScrollTo().performTextInput("012345")
        ui.onNodeWithText("Xác nhận mã", substring = false).performScrollTo().performClick()
        ui.waitUntil(5000) { completedEmail.isNotEmpty() }
        assertEquals("new@example.com", completedEmail)
        assertNull(Network.session.value)
        assertEquals("", vm.state.code)
    }

    @Test fun backReturnsToLogin() {
        screen()
        ui.onNodeWithText("Về đăng nhập").performScrollTo().performClick()
        assertTrue(returned)
    }

    @Test fun expiredInitialRequestOffersRestart() {
        screen(start = { _, _ -> throw ApiException("REGISTRATION_CODE_EXPIRED", 409, false, "Mã đã hết hạn.") })
        fill()
        ui.waitUntil(5000) { vm.state.restartRequired }
        ui.onNodeWithText("Đăng ký lại").performScrollTo().performClick()
        assertFalse(vm.state.restartRequired)
        assertEquals("", vm.state.password)
        ui.onNodeWithText("Gửi mã xác thực", substring = false).assertExists()
    }

    @Test fun loginHasRegistrationEntryAndReturnsFromIt() {
        ui.runOnUiThread {
            Network.update(null)
            ui.activity.setContent { PhotoTheme { LoginScreen() } }
        }
        ui.onNodeWithText("Tạo tài khoản", substring = false).performScrollTo().performClick()
        ui.onNodeWithText("Tên hiển thị").assertExists()
        ui.onNodeWithText("Về đăng nhập").performScrollTo().performClick()
        ui.onNodeWithText("Đăng nhập", substring = false).assertExists()
        assertNull(Network.session.value)
    }
}
