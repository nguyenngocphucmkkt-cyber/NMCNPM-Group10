package vn.group10.photos.feature.auth

import android.graphics.Bitmap
import androidx.compose.ui.graphics.asAndroidBitmap
import androidx.compose.ui.test.captureToImage
import androidx.compose.ui.test.junit4.ComposeContentTestRule
import androidx.compose.ui.test.onRoot
import androidx.test.platform.app.InstrumentationRegistry
import java.io.File

/** Chỉ chụp dữ liệu UI tổng hợp khi người chạy bật captureAuthUi=1. */
internal fun ComposeContentTestRule.captureAuthUi(name: String) {
    if (InstrumentationRegistry.getArguments().getString("captureAuthUi") != "1") return
    val context = InstrumentationRegistry.getInstrumentation().targetContext
    File(context.filesDir, name).outputStream().use {
        check(onRoot().captureToImage().asAndroidBitmap().compress(Bitmap.CompressFormat.PNG, 100, it))
    }
}
