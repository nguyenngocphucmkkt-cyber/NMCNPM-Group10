package vn.group10.photos.feature.auth

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File
import org.json.JSONObject
import org.junit.After
import org.junit.AfterClass
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.core.MainActivity
import vn.group10.photos.core.Network

/** Opt-in real app/HTTP/Supabase checks; credentials are read from app-private storage. */
class AuthSupabaseTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()
    @After fun clear() { Network.update(null) }
    companion object {
        private fun credentialsFile() = File(InstrumentationRegistry.getInstrumentation().targetContext.filesDir, "auth-e2e.json")
        @JvmStatic @AfterClass fun removePrivateFixture() { credentialsFile().delete() }
    }
    private fun fixture(mode: String): JSONObject {
        assumeTrue(InstrumentationRegistry.getArguments().getString(mode) == "1")
        val file = credentialsFile()
        assertTrue("Provide the temporary app-private fixture before this test", file.isFile)
        ui.runOnIdle { Network.update(null) }
        return JSONObject(file.readText())
    }
    private fun waitFor(matcher: SemanticsMatcher) {
        ui.waitUntil(45_000) { ui.onAllNodes(matcher).fetchSemanticsNodes().isNotEmpty() }
    }
    private fun fill(account: JSONObject, password: String = account.getString("password")) {
        ui.onNodeWithText("Email").performTextReplacement(account.getString("email"))
        ui.onNodeWithText("Mật khẩu").performTextReplacement(password)
    }
    private fun submit() = ui.onNodeWithText("Đăng nhập", substring = false).performScrollTo().performClick()
    @Test fun realNetworkFailureKeepsTheLoginScreen() {
        val account = fixture("authOffline").getJSONArray("accounts").getJSONObject(0)
        fill(account); submit()
        waitFor(hasText("Mất kết nối. Bạn có thể thử lại."))
        ui.onNodeWithTag("bottom-navigation").assertDoesNotExist()
        ui.onNodeWithText("Đăng nhập", substring = false).assertIsEnabled()
    }
    @Test fun wrongPasswordIsRejectedBySupabaseBackedApi() {
        val account = fixture("authSupabase").getJSONArray("accounts").getJSONObject(0)
        fill(account, "DefinitelyWrongPassword1"); submit()
        waitFor(hasText("Email hoặc mật khẩu không đúng."))
        ui.onNodeWithTag("bottom-navigation").assertDoesNotExist()
        ui.onNodeWithText("Đăng nhập", substring = false).assertIsEnabled()
    }
    @Test fun loginRefreshLogoutAndSwitchAccountThroughTheRealApi() {
        val accounts = fixture("authSupabase").getJSONArray("accounts")
        for (index in 0 until accounts.length()) {
            val account = accounts.getJSONObject(index)
            fill(account); submit()
            waitFor(hasTestTag("bottom-navigation"))
            ui.onNode(hasText("Thư viện") and hasClickAction()).assertIsSelected()
            val sessionScope = Network.session.value?.scope
            ui.runOnIdle {
                val active = requireNotNull(Network.session.value)
                Network.update(active.copy(accessToken = "android-auth-invalid-access"))
            }
            ui.onNode(hasText("Tài khoản") and hasClickAction()).performClick()
            waitFor(hasText(account.getString("displayName")))
            ui.runOnIdle {
                assertTrue("Access token must have been refreshed", Network.session.value?.accessToken != "android-auth-invalid-access")
                assertTrue("Refresh must preserve the account scope", Network.session.value?.scope == sessionScope)
            }
            ui.onNodeWithText(account.getString("email")).assertIsDisplayed()
            ui.onNodeWithText("Đăng xuất").performClick()
            waitFor(hasText("Đăng nhập", substring = false))
            ui.onNodeWithTag("bottom-navigation").assertDoesNotExist()
            ui.onNodeWithText(account.getString("email")).assertDoesNotExist()
        }
    }
}
