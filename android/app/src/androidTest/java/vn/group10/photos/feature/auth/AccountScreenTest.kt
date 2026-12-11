package vn.group10.photos.feature.auth

import androidx.activity.compose.setContent
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.core.MainActivity
import vn.group10.photos.core.Network
import vn.group10.photos.core.PhotoTheme
import vn.group10.photos.feature.library.model.Quota

/** Dữ liệu hiển thị tổng hợp; không gọi Backend hoặc Storage. */
class AccountScreenTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    private val quota = Quota(5242880, 2097152, 10485760, 3145728)
    private var refreshes = 0
    private var logouts = 0

    @After fun clear() { Network.update(null) }

    private fun screen(state: AccountUiState) {
        compose.runOnUiThread {
            Network.update(null)
            compose.activity.setContent {
                PhotoTheme { AccountContent(state, { refreshes++ }, { logouts++ }) }
            }
        }
    }

    @Test fun quotaFailureWithoutDataDoesNotShowZeroUsage() {
        screen(AccountUiState(name = "Demo A", email = "demo.a@example.com", quotaError = "Mất kết nối."))
        compose.onNodeWithText("Chưa tải được dung lượng.").assertIsDisplayed()
        compose.onNodeWithText("0 B", substring = true).assertDoesNotExist()
        compose.onNodeWithText("Tải lại thông tin").performScrollTo().performClick()
        compose.runOnIdle { assertEquals(1, refreshes) }
    }

    @Test fun cachedQuotaRemainsVisibleAlongsideTheRetryMessage() {
        screen(AccountUiState(name = "Demo A", email = "demo.a@example.com", quota = quota,
            quotaError = "Mất kết nối."))
        compose.onNodeWithText("5.0 MB / 10.0 MB").assertIsDisplayed()
        compose.onNodeWithText("Còn lại 3.0 MB").assertIsDisplayed()
        compose.onNodeWithText("Đang tải lên: 2.0 MB").assertIsDisplayed()
        compose.captureAuthUi("auth-ui-account.png")
        compose.onNodeWithText("Tải lại thông tin").performScrollTo().assertIsEnabled()
    }

    @Test fun logoutIsAvailableWhenQuotaCannotBeLoaded() {
        screen(AccountUiState(name = "Demo A", quotaError = "Mất kết nối."))
        compose.onNodeWithText("Đăng xuất").performScrollTo().performClick()
        compose.runOnIdle { assertEquals(1, logouts) }
    }

    @Test fun loadingDisablesRefreshAndSigningOutDisablesLogout() {
        screen(AccountUiState(name = "Demo A", quota = quota, loading = true, signingOut = true))
        compose.onNodeWithContentDescription("Tải lại thông tin tài khoản").assertIsNotEnabled()
        compose.onNodeWithText("Đang đăng xuất…").performScrollTo().assertIsNotEnabled()
    }
}
