package vn.group10.photos.core

import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.SideEffect
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat
import android.app.Activity
import android.content.Context
import android.content.ContextWrapper

private val LightColors = lightColorScheme(
    primary = Color(0xFF146C78), onPrimary = Color.White,
    primaryContainer = Color(0xFFC9EDF1), onPrimaryContainer = Color(0xFF00363D),
    secondary = Color(0xFF50666A), onSecondary = Color.White,
    secondaryContainer = Color(0xFFD4E7EA), onSecondaryContainer = Color(0xFF0D2327),
    tertiary = Color(0xFF496581), onTertiary = Color.White,
    tertiaryContainer = Color(0xFFD1E5FF), onTertiaryContainer = Color(0xFF0A2E49),
    background = Color(0xFFF6FAFB), onBackground = Color(0xFF172025),
    surface = Color(0xFFF6FAFB), onSurface = Color(0xFF172025),
    surfaceVariant = Color(0xFFDDE7E9), onSurfaceVariant = Color(0xFF404B50), outline = Color(0xFF6F7C80),
    surfaceContainerLowest = Color.White, surfaceContainerLow = Color(0xFFEFF5F6),
    surfaceContainer = Color(0xFFE8F0F2), surfaceContainerHigh = Color(0xFFE2EBEE), surfaceContainerHighest = Color(0xFFDCE6E9),
)
private val DarkColors = darkColorScheme(
    primary = Color(0xFF83D2DD), onPrimary = Color(0xFF00373F),
    primaryContainer = Color(0xFF00505A), onPrimaryContainer = Color(0xFFA5EEFA),
    secondary = Color(0xFFB4CBCF), onSecondary = Color(0xFF20363A),
    secondaryContainer = Color(0xFF384F53), onSecondaryContainer = Color(0xFFD0E7EC),
    tertiary = Color(0xFFA6CAED), onTertiary = Color(0xFF10334D),
    tertiaryContainer = Color(0xFF2C4B66), onTertiaryContainer = Color(0xFFD1E5FF),
    background = Color(0xFF101719), onBackground = Color(0xFFDEE6E8),
    surface = Color(0xFF101719), onSurface = Color(0xFFDEE6E8),
    surfaceVariant = Color(0xFF3E4A4E), onSurfaceVariant = Color(0xFFBECDD1), outline = Color(0xFF89989D),
    surfaceContainerLowest = Color(0xFF0B1214), surfaceContainerLow = Color(0xFF172123),
    surfaceContainer = Color(0xFF1B2527), surfaceContainerHigh = Color(0xFF263033), surfaceContainerHighest = Color(0xFF303B3E),
)

@Composable
fun PhotoTheme(content: @Composable () -> Unit) {
    val dark = isSystemInDarkTheme()
    val view = LocalView.current
    SideEffect {
        view.context.activity()?.let { activity ->
            WindowCompat.getInsetsController(activity.window, view).apply {
                isAppearanceLightStatusBars = !dark
                isAppearanceLightNavigationBars = !dark
            }
        }
    }
    MaterialTheme(colorScheme = if (dark) DarkColors else LightColors, content = content)
}

private tailrec fun Context.activity(): Activity? = when (this) {
    is Activity -> this
    is ContextWrapper -> baseContext.activity()
    else -> null
}
