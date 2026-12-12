package vn.group10.photos

import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.After
import org.junit.Assert.assertEquals
import org.junit.Assume.assumeTrue
import org.junit.Rule
import org.junit.Test
import vn.group10.photos.core.MainActivity
import vn.group10.photos.core.Network

/** Real API only. The supplied account needs searchable sea photos and free search quota. */
class PhotoAppE2eTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()
    @After fun clear() { Network.update(null) }

    private fun waitFor(matcher: SemanticsMatcher, timeout: Long = 120_000) {
        ui.waitUntil(timeout) { ui.onAllNodes(matcher).fetchSemanticsNodes().isNotEmpty() }
    }
    private fun tab(label: String) { ui.onNode(hasText(label) and hasClickAction()).performClick() }
    private fun chat(text: String) {
        ui.onNodeWithText("Nhắn trợ lý").performTextReplacement(text)
        ui.onNodeWithContentDescription("Gửi").performClick()
    }
    @Test fun loginLibrarySearchChatConfirmOpenAlbumAndLogout() {
        val args = InstrumentationRegistry.getArguments()
        assumeTrue(args.getString("e2e") == "1")
        assertEquals("http://localhost:8000/v1/", BuildConfig.API_BASE_URL)
        val email = requireNotNull(args.getString("email")) { "Thiếu instrumentation arg email" }
        val password = requireNotNull(args.getString("password")) { "Thiếu instrumentation arg password" }
        ui.runOnIdle { Network.update(null) }
        ui.onNodeWithText("Email").performTextReplacement(email)
        ui.onNodeWithText("Mật khẩu").performTextReplacement(password)
        ui.onNodeWithText("Đăng nhập", substring = false).performScrollTo().performClick()
        waitFor(hasText("Thư viện") and hasClickAction())
        ui.onNode(hasText("Thư viện") and hasClickAction()).assertIsSelected()
        waitFor(hasTestTag("library-photo"))
        tab("Tìm kiếm")
        ui.onNodeWithText("Mô tả ảnh").performTextReplacement("biển")
        ui.onNodeWithText("Tìm ảnh").performScrollTo().performClick()
        waitFor(hasText("Tìm thấy", substring = true))
        tab("Trợ lý")
        chat("Tìm ảnh biển")
        waitFor(hasText("Tìm thấy", substring = true))
        val name = "Demo biển ${System.currentTimeMillis()}"
        chat("Tạo album $name từ các ảnh này")
        ui.waitUntil(120_000) {
            ui.onAllNodesWithText("Xác nhận tạo album").fetchSemanticsNodes().isNotEmpty() ||
                ui.onAllNodesWithText("Đồng ý dùng kết quả một phần").fetchSemanticsNodes().isNotEmpty()
        }
        if (ui.onAllNodesWithText("Đồng ý dùng kết quả một phần").fetchSemanticsNodes().isNotEmpty()) {
            ui.onNodeWithText("Đồng ý dùng kết quả một phần").performScrollTo().performClick()
            waitFor(hasText("Xác nhận tạo album"))
        }
        ui.onNodeWithTag("assistant-messages").performScrollToNode(hasText("Xác nhận tạo album"))
        ui.onNodeWithText("Xác nhận tạo album").performScrollTo().performClick()
        waitFor(hasText("Mở album"))
        ui.onNodeWithText("Mở album").performScrollTo().performClick()
        waitFor(hasTestTag("album-photo"))
        ui.onNodeWithText(name).assertExists()
        tab("Thư viện")
        tab("Tài khoản")
        ui.onNodeWithText("Đăng xuất").performClick()
        waitFor(hasText("Đăng nhập", substring = false))
        ui.onNodeWithText("Email").assertIsDisplayed()
    }
}
