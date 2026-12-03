package vn.group10.photos.feature.search

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import org.junit.After
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.core.MainActivity
import vn.group10.photos.core.Network
import vn.group10.photos.core.Session

class SearchNavigationTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    @After fun clear() { Network.update(null) }

    @Test fun signInAndAccountSwitchResetSearchFields() {
        compose.onNodeWithText("Tìm kiếm").performClick()
        compose.onNodeWithText("Đăng nhập để tìm trong thư viện của bạn.").assertIsDisplayed()
        compose.runOnIdle { Network.update(Session("A","instrumentation-only")) }
        compose.onNodeWithText("Chữ trong ảnh").performTextInput("Hội An")
        compose.onNodeWithText("Hội An").assertExists()
        compose.runOnIdle { Network.update(Session("B","another-test-session")) }
        compose.onNodeWithText("Hội An").assertDoesNotExist()
        compose.onNodeWithText("Tìm ảnh").assertIsNotEnabled()
    }
}
