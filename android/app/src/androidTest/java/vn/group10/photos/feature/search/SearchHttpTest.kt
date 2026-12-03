package vn.group10.photos.feature.search

import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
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

class SearchHttpTest {
    @get:Rule val ui = createAndroidComposeRule<MainActivity>()
    @After fun clear() { Network.update(null) }

    @Test fun existingOcrAndEmptyResultOnSeededApi() {
        assumeTrue(InstrumentationRegistry.getArguments().getString("searchFixture") == "1")
        val api = Retrofit.Builder().baseUrl("http://localhost:8016/v1/").build().create(SearchApi::class.java)
        ui.runOnUiThread {
            Network.update(Session("A","fixture-a"))
            ui.activity.setContent {
                Column(Modifier.verticalScroll(rememberScrollState())) {
                    SearchScreen(repository = { SearchRepository(it,api) })
                }
            }
        }
        val field=ui.onNodeWithText("Chữ trong ảnh")
        fun query(text:String, expected:String) {
            field.performScrollTo().performTextReplacement(text)
            ui.onNodeWithText("Tìm ảnh").performScrollTo().performClick()
            ui.waitUntil(12000) { ui.onAllNodesWithText(expected).fetchSemanticsNodes().isNotEmpty() }
            ui.onNodeWithText(expected).performScrollTo().assertIsDisplayed()
        }
        query("da nang","Tìm thấy 1 ảnh")
        query("vườn sao băng","Không có ảnh phù hợp.")
    }
}
