package vn.group10.photos.feature.search

import androidx.activity.compose.setContent
import androidx.compose.material3.Text
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import org.junit.After
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.core.*

class SearchNavigationTest {
    @get:Rule val compose = createAndroidComposeRule<MainActivity>()
    @After fun clear() { Network.update(null) }

    private fun shell() {
        compose.runOnUiThread {
            Network.update(null)
            compose.activity.setContent {
                PhotoTheme {
                    PhotoShell(screens = mapOf(Destination.LIBRARY to { Text("Thư viện kiểm thử") }))
                }
            }
        }
    }
    private fun tab(text: String) = compose.onNode(hasText(text) and hasClickAction()).performClick()

    @Test fun signInAndAccountSwitchResetSearchFields() {
        shell()
        compose.onNodeWithText("Tìm kiếm").assertDoesNotExist()
        compose.runOnIdle { Network.update(Session("A", "instrumentation-only")) }
        tab("Tìm kiếm")
        compose.onNodeWithText("Chữ trong ảnh").performTextInput("Hội An")
        compose.onNodeWithText("Hội An").assertExists()
        compose.runOnIdle { Network.update(Session("B", "another-test-session")) }
        tab("Tìm kiếm")
        compose.onNodeWithText("Hội An").assertDoesNotExist()
        compose.onNodeWithText("Tìm ảnh").assertIsNotEnabled()
    }

    @Test fun signedOutSearchExplainsThatLoginIsRequired() {
        compose.runOnUiThread {
            Network.update(null)
            compose.activity.setContent { PhotoTheme { SearchScreen() } }
        }
        compose.onNodeWithText("Đăng nhập để tìm trong thư viện của bạn.").assertIsDisplayed()
    }

    @Test fun tabSwitchAndBackKeepSearchInput() {
        shell()
        compose.runOnIdle { Network.update(Session("A", "instrumentation-only")) }
        compose.onNode(hasText("Thư viện") and hasClickAction()).assertIsSelected()
        tab("Tìm kiếm")
        compose.onNodeWithText("Chữ trong ảnh").performTextInput("Hội An")
        tab("Thư viện")
        tab("Tìm kiếm")
        compose.onNodeWithText("Hội An").assertExists()
        compose.runOnUiThread { compose.activity.onBackPressedDispatcher.onBackPressed() }
        compose.onNode(hasText("Thư viện") and hasClickAction()).assertIsSelected()
        tab("Tìm kiếm")
        compose.onNodeWithText("Hội An").assertExists()
    }
}
