package vn.group10.photos

import androidx.compose.ui.test.*
import androidx.compose.ui.graphics.asAndroidBitmap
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
    private fun capture(name: String) {
        val instrumentation = InstrumentationRegistry.getInstrumentation()
        if (InstrumentationRegistry.getArguments().getString("screenshots") != "1") return
        if (name in listOf("02-library", "03-search-results", "05-album")) {
            ui.waitUntil(30_000) {
                val ready = ui.onAllNodesWithTag("loaded-photo", useUnmergedTree = true).fetchSemanticsNodes().size
                val expected = when (name) {
                    "02-library" -> 1 + ui.onAllNodesWithTag("library-photo").fetchSemanticsNodes().size
                    "05-album" -> 1 + ui.onAllNodesWithTag("album-photo").fetchSemanticsNodes().size
                    else -> 1
                }
                ready >= expected
            }
        }
        ui.waitForIdle()
        // Wait for the emulator compositor to present the decoded images before capturing its display.
        instrumentation.uiAutomation.waitForIdle(350, 3_000)
        val dir = java.io.File(instrumentation.targetContext.getExternalFilesDir(null), "ui-review")
        dir.mkdirs()
        ui.mainClock.advanceTimeBy(400)
        ui.waitForIdle()
        val bitmap = ui.onRoot().captureToImage().asAndroidBitmap()
        try {
            java.io.File(dir, "$name.png").outputStream().use { out ->
                check(bitmap.compress(android.graphics.Bitmap.CompressFormat.PNG, 100, out))
            }
        } finally { bitmap.recycle() }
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
        capture("01-login")
        ui.onNodeWithText("Email").performTextReplacement(email)
        ui.onNodeWithText("Mật khẩu").performTextReplacement(password)
        ui.onNodeWithText("Đăng nhập", substring = false).performScrollTo().performClick()
        waitFor(hasText("Thư viện") and hasClickAction())
        ui.onNode(hasText("Thư viện") and hasClickAction()).assertIsSelected()
        waitFor(hasTestTag("library-photo"))
        capture("02-library")
        tab("Tìm kiếm")
        ui.onNodeWithText("Mô tả ảnh").performTextReplacement("biển")
        ui.runOnUiThread { ui.activity.currentFocus?.clearFocus() }
        ui.onNodeWithText("Tìm ảnh").performScrollTo().performClick()
        waitFor(hasText("Tìm thấy", substring = true))
        waitFor(hasText("Kết quả tìm kiếm"))
        capture("03-search-results")
        tab("Trợ lý")
        chat("Tìm ảnh biển")
        waitFor(hasText("Tìm thấy", substring = true))
        val name = "Ngày ở biển · ${java.time.LocalTime.now().format(java.time.format.DateTimeFormatter.ofPattern("HH-mm-ss"))}"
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
        capture("04-confirmation")
        ui.onNodeWithText("Xác nhận tạo album").performScrollTo().performClick()
        waitFor(hasText("Mở album"))
        ui.onNodeWithText("Mở album").performScrollTo().performClick()
        waitFor(hasTestTag("album-photo"))
        ui.onNodeWithText(name).assertExists()
        capture("05-album")
        ui.onNodeWithText("Chọn ảnh để gỡ khỏi album").performClick()
        ui.onNodeWithText("Gỡ 0 ảnh").assertIsNotEnabled()
        ui.onNodeWithText("Hủy").performClick()
        ui.onNodeWithText("Chọn ảnh để gỡ khỏi album").assertExists()
        tab("Thư viện")
        tab("Tài khoản")
        ui.onNodeWithText("Đăng xuất").performClick()
        waitFor(hasText("Đăng nhập", substring = false))
        ui.onNodeWithText("Email").assertIsDisplayed()
    }
}
