package vn.group10.photos.feature.search

import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.test.*
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.After
import org.junit.Assume.assumeTrue
import org.junit.Rule
import org.junit.Test
import retrofit2.Retrofit
import vn.group10.photos.core.MainActivity
import vn.group10.photos.core.Network
import vn.group10.photos.core.Session
import vn.group10.photos.core.PhotoTheme

class SearchHttpTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()
    @After fun clear() { Network.update(null) }

    @Test fun existingOcrAndEmptyResultOnSeededApi() {
        assumeTrue(InstrumentationRegistry.getArguments().getString("searchFixture") == "1")
        val api = Retrofit.Builder().baseUrl("http://localhost:8016/v1/").build().create(SearchApi::class.java)
        ui.runOnUiThread {
            ui.activity.setContent {
                PhotoTheme {
                    SearchScreen(repository = { SearchRepository(it,api) }, thumbnail = { Box(Modifier.fillMaxWidth().aspectRatio(1f)) })
                }
            }
            Network.update(Session("A","fixture-a"))
        }
        val field=ui.onNodeWithText("Chữ trong ảnh")
        fun query(text:String, expected:String) {
            ui.onNodeWithTag("search-results").performScrollToIndex(0)
            val edit = ui.onAllNodesWithText("Sửa điều kiện tìm kiếm")
            if (edit.fetchSemanticsNodes().isNotEmpty()) edit[0].performScrollTo().performClick()
            field.performScrollTo().performTextReplacement(text)
            ui.onNodeWithText("Tìm ảnh").performScrollTo().performClick()
            ui.waitUntil(12000) { ui.onAllNodesWithText(expected).fetchSemanticsNodes().isNotEmpty() }
            ui.onNodeWithText(expected).performScrollTo().assertIsDisplayed()
        }
        query("da nang","Tìm thấy 1 ảnh")
        query("vườn sao băng","Chưa tìm thấy ảnh trong phần đã xử lý.")
    }
}
