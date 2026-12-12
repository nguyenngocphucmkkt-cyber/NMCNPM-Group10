package vn.group10.photos.feature.auth

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.platform.app.InstrumentationRegistry
import android.os.SystemClock
import java.io.File
import java.time.Instant
import org.json.JSONObject
import org.junit.After
import org.junit.AfterClass
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.core.MainActivity
import vn.group10.photos.core.Network
import vn.group10.photos.feature.library.model.formatBytes

/** Opt-in real app/HTTP/Supabase checks; credentials are read from app-private storage. */
class AuthSupabaseTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()
    @After fun clear() { Network.update(null) }
    private var startedAt = 0L
    private var accountIndex = -1
    companion object {
        private fun credentialsFile() = File(InstrumentationRegistry.getInstrumentation().targetContext.filesDir, "auth-e2e.json")
        @JvmStatic @AfterClass fun removePrivateFixture() { credentialsFile().delete() }
    }
    private fun fixture(mode: String): JSONObject {
        assumeTrue(InstrumentationRegistry.getArguments().getString(mode) == "1")
        val file = credentialsFile()
        assertTrue("Provide the temporary app-private fixture before this test", file.isFile)
        startedAt = SystemClock.elapsedRealtime()
        traceFile().writeText("")
        trace("fixture_loaded")
        ui.runOnIdle { Network.update(null) }
        return JSONObject(file.readText())
    }
    private fun traceFile() = File(InstrumentationRegistry.getInstrumentation().targetContext.filesDir, "auth-e2e-trace.jsonl")
    private fun trace(step: String) {
        // Only fixed step names and timings; credentials and session values never leave RAM.
        traceFile().appendText(JSONObject().put("step", step).put("accountIndex", accountIndex)
            .put("recordedAt", Instant.now().toString())
            .put("elapsedMs", SystemClock.elapsedRealtime() - startedAt).toString() + "\n")
    }
    private fun waitFor(matcher: SemanticsMatcher, step: String) {
        trace("waiting_$step")
        ui.waitUntil(45_000) { ui.onAllNodes(matcher).fetchSemanticsNodes().isNotEmpty() }
        trace(step)
    }
    private fun fill(account: JSONObject, password: String = account.getString("password")) {
        ui.onNodeWithText("Email").performScrollTo().performTextReplacement(account.getString("email"))
        ui.onNodeWithText("Mật khẩu").performScrollTo().performTextReplacement(password)
    }
    private fun submit() = ui.onNodeWithText("Đăng nhập", substring = false).performScrollTo().performClick()
    @Test fun realNetworkFailureKeepsTheLoginScreen() {
        val account = fixture("authOffline").getJSONArray("accounts").getJSONObject(0)
        fill(account); submit()
        waitFor(hasText("Mất kết nối. Bạn có thể thử lại."), "network_error")
        ui.onNodeWithTag("bottom-navigation").assertDoesNotExist()
        ui.onNodeWithText("Đăng nhập", substring = false).assertIsEnabled()
    }
    @Test fun wrongPasswordIsRejectedBySupabaseBackedApi() {
        val account = fixture("authSupabase").getJSONArray("accounts").getJSONObject(0)
        fill(account, "DefinitelyWrongPassword1"); submit()
        waitFor(hasText("Email hoặc mật khẩu không đúng."), "invalid_credentials")
        ui.onNodeWithTag("bottom-navigation").assertDoesNotExist()
        ui.onNodeWithText("Đăng nhập", substring = false).assertIsEnabled()
    }
    @Test fun loginRefreshLogoutAndSwitchAccountThroughTheRealApi() {
        val data = fixture("authSupabase")
        val accounts = data.getJSONArray("accounts")
        val quota = formatBytes(data.getLong("quotaBytes"))
        assertTrue("This acceptance check requires both accounts A and B", accounts.length() == 2)
        try {
            for (index in 0 until accounts.length()) {
                accountIndex = index
                val account = accounts.getJSONObject(index)
                trace("login_started")
                fill(account); submit()
                waitFor(hasTestTag("bottom-navigation"), "library_opened")
                ui.onNode(hasText("Thư viện") and hasClickAction()).assertIsSelected()
                val sessionScope = requireNotNull(Network.session.value).scope
                ui.runOnIdle {
                    val active = requireNotNull(Network.session.value)
                    Network.update(active.copy(accessToken = "android-auth-invalid-access"))
                }
                trace("invalid_access_injected")
                ui.onNode(hasText("Tài khoản") and hasClickAction()).performClick()
                ui.waitUntil(45_000) {
                    Network.session.value?.let { it.scope == sessionScope && it.accessToken != "android-auth-invalid-access" } == true
                }
                trace("refresh_completed")
                waitFor(hasText(account.getString("displayName")), "profile_loaded")
                waitFor(hasText("0 B / $quota"), "quota_loaded")
                ui.runOnIdle {
                    assertTrue("Refresh must preserve the account scope", Network.session.value?.scope == sessionScope)
                }
                ui.onNodeWithText(account.getString("email")).performScrollTo().assertIsDisplayed()
                ui.onNodeWithText("Đăng xuất").performScrollTo().performClick()
                waitFor(hasText("Đăng nhập", substring = false), "logout_completed")
                ui.onNodeWithTag("bottom-navigation").assertDoesNotExist()
                ui.onNodeWithText(account.getString("email")).assertDoesNotExist()
            }
            trace("account_switch_passed")
        } catch (failure: Throwable) {
            trace("failed_" + failure.javaClass.simpleName)
            throw failure
        }
    }
}
