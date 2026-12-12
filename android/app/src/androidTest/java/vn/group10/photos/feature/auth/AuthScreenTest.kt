package vn.group10.photos.feature.auth

import androidx.activity.compose.setContent
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.semantics.SemanticsProperties
import java.io.IOException
import kotlinx.coroutines.CompletableDeferred
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.core.ApiException
import vn.group10.photos.core.MainActivity
import vn.group10.photos.core.Network
import vn.group10.photos.core.PhotoTheme
import vn.group10.photos.core.Session

/** Real Compose controls on the emulator; login responses are explicit fixtures. */
class AuthScreenTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private lateinit var vm: AuthViewModel
    private var signedIn: Session? = null
    private val session = Session("ui-test", "fixture-access", refreshToken = "fixture-refresh")

    @After fun clear() { Network.update(null) }

    private fun screen(request: suspend (String, String) -> Session = { _, _ -> session }) {
        compose.runOnUiThread {
            Network.update(null)
            vm = AuthViewModel(request) { signedIn = it }
            compose.activity.setContent { PhotoTheme { LoginScreen(vm) } }
        }
    }

    private fun fill() {
        compose.onNodeWithText("Email").performTextInput("demo.a@example.com")
        compose.onNodeWithText("Mật khẩu").performTextInput("ExamplePassword1")
    }

    private fun submit() = compose.onNodeWithText("Đăng nhập", substring = false).performScrollTo().performClick()

    @Test fun missingMessagesDisappearAsTheirFieldsAreFilled() {
        screen()
        submit()
        compose.onNodeWithText("Vui lòng nhập email.").assertIsDisplayed()
        compose.onNodeWithText("Vui lòng nhập mật khẩu.").assertIsDisplayed()
        compose.onNodeWithText("Email").performTextInput("demo.a@example.com")
        compose.onNodeWithText("Vui lòng nhập email.").assertDoesNotExist()
        compose.onNodeWithText("Vui lòng nhập mật khẩu.").assertIsDisplayed()
        compose.onNodeWithText("Mật khẩu").performTextInput("ExamplePassword1")
        compose.onNodeWithText("Vui lòng nhập mật khẩu.").assertDoesNotExist()
    }

    @Test fun missingPasswordDoesNotMarkACompletedEmail() {
        screen()
        compose.captureAuthUi("auth-ui-login.png")
        compose.onNodeWithText("Email").performTextInput("demo.a@example.com")
        submit()
        compose.onNodeWithText("Vui lòng nhập mật khẩu.").assertIsDisplayed()
        compose.onNodeWithText("Vui lòng nhập email.").assertDoesNotExist()
    }

    @Test fun invalidCredentialsAreShownAndClearedWhenEdited() {
        screen { _, _ -> throw ApiException("INVALID_CREDENTIALS", 401, false, "rejected") }
        fill()
        submit()
        compose.onNodeWithText("Email hoặc mật khẩu không đúng.").assertIsDisplayed()
        compose.runOnIdle { assertNull(signedIn) }
        compose.onNodeWithText("Mật khẩu").performTextReplacement("CorrectedPassword1")
        compose.onNodeWithText("Email hoặc mật khẩu không đúng.").assertDoesNotExist()
    }

    @Test fun offlineLoginKeepsInputAndAllowsRetry() {
        var calls = 0
        screen { _, _ -> if (++calls == 1) throw IOException("offline") else session }
        fill()
        submit()
        compose.onNodeWithText("Mất kết nối. Bạn có thể thử lại.").assertIsDisplayed()
        compose.runOnIdle {
            assertEquals("demo.a@example.com", vm.email)
            assertEquals("ExamplePassword1", vm.password)
            assertNull(signedIn)
        }
        submit()
        compose.runOnIdle {
            assertEquals(session, signedIn)
            assertEquals("", vm.password)
        }
    }

    @Test fun loadingDisablesSubmitAndBothFields() {
        val response = CompletableDeferred<Session>()
        screen { _, _ -> response.await() }
        fill()
        submit()
        compose.onNodeWithText("Đang đăng nhập…").assertIsNotEnabled()
        compose.onNodeWithText("Email").assertIsNotEnabled()
        compose.onNodeWithText("Mật khẩu").assertIsNotEnabled()
        compose.runOnIdle { response.complete(session) }
        compose.onNodeWithText("Đăng nhập", substring = false).assertIsEnabled()
    }

    @Test fun keyboardNextFocusesPasswordAndDoneSubmits() {
        screen()
        compose.onNodeWithText("Email").performTextInput("demo.a@example.com")
        compose.onNodeWithText("Email").performImeAction()
        compose.onNodeWithText("Mật khẩu").assertIsFocused().performTextInput("ExamplePassword1")
        compose.onNodeWithText("Mật khẩu").performImeAction()
        compose.runOnIdle { assertEquals(session, signedIn) }
    }

    @Test fun passwordCanBeShownAndHiddenWithoutChangingItsValue() {
        screen()
        fill()
        compose.onNodeWithText("Mật khẩu").assert(SemanticsMatcher.keyIsDefined(SemanticsProperties.Password))
        compose.onNodeWithContentDescription("Hiện mật khẩu").performClick()
        compose.onNodeWithText("Mật khẩu").assert(SemanticsMatcher("Mật khẩu đang hiển thị") {
            !it.config.contains(SemanticsProperties.Password)
        })
        compose.runOnIdle { assertEquals("ExamplePassword1", vm.password) }
        compose.onNodeWithContentDescription("Ẩn mật khẩu").performClick()
        compose.onNodeWithText("Mật khẩu").assert(SemanticsMatcher.keyIsDefined(SemanticsProperties.Password))
    }
}
