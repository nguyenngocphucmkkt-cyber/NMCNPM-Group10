package vn.group10.photos.feature.auth

import androidx.activity.compose.setContent
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import org.junit.After
import org.junit.Assert.*
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.core.*

/** Credential acquisition and API results are fixtures, not a real Google account login. */
class GoogleAuthScreenTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private lateinit var google: GoogleAuthViewModel
    private val pending = GoogleLoginResult.LinkRequired("00000000-0000-4000-8000-000000000401", "a***@example.com", "2026-12-12T00:00:00+07:00")
    private val session = Session("fixture-google", "fixture-access", refreshToken = "fixture-refresh")
    private var signedIn: Session? = null
    private var linkCalls = 0
    @After fun clear() { Network.update(null) }

    private fun screen(result: GoogleLoginResult = pending, token: String? = "fixture-token") {
        compose.runOnUiThread {
            Network.update(null)
            google = GoogleAuthViewModel({ result }, { _, _ -> linkCalls++; GoogleLoginResult.SignedIn(session) }, { signedIn = it }, { true })
            compose.activity.setContent { PhotoTheme { LoginScreen(AuthViewModel(), google, { token }) } }
        }
    }

    private fun clickGoogle() = compose.onNodeWithText("Tiếp tục với Google").performScrollTo().performClick()

    @Test fun collisionOpensDialogAndCancelKeepsUserSignedOut() {
        screen(); clickGoogle()
        compose.onNodeWithText("Liên kết tài khoản Google").assertIsDisplayed()
        compose.onNodeWithText("Mật khẩu tài khoản hiện có").performTextInput("ExistingPassword1")
        compose.onNodeWithText("Hủy").performClick()
        compose.onNodeWithText("Liên kết tài khoản Google").assertDoesNotExist()
        compose.runOnIdle { assertNull(signedIn); assertEquals(0, linkCalls); assertEquals("", google.password) }
    }

    @Test fun confirmationUsesExistingPasswordBeforeOpeningApp() {
        screen(); clickGoogle()
        compose.onNodeWithText("Mật khẩu tài khoản hiện có").performTextInput("ExistingPassword1")
        compose.onNodeWithText("Liên kết và đăng nhập").performClick()
        compose.runOnIdle { assertEquals(session, signedIn); assertEquals(1, linkCalls); assertEquals("", google.password) }
    }

    @Test fun newGoogleAccountCanSignInWithoutPasswordFields() {
        screen(GoogleLoginResult.SignedIn(session)); clickGoogle()
        compose.runOnIdle { assertEquals(session, signedIn); assertEquals(0, linkCalls) }
    }

    @Test fun cancellingGooglePickerDoesNotOpenLinkDialog() {
        screen(token = null); clickGoogle()
        compose.onNodeWithText("Liên kết tài khoản Google").assertDoesNotExist()
        compose.runOnIdle { assertNull(signedIn); assertEquals("", google.error) }
    }
}
