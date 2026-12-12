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
    primary = Color(0xFF5143AB), onPrimary = Color.White,
    primaryContainer = Color(0xFFE9E4FF), onPrimaryContainer = Color(0xFF211650),
    secondary = Color(0xFF575676), onSecondary = Color.White,
    secondaryContainer = Color(0xFFE5E4F8), onSecondaryContainer = Color(0xFF211F38),
    tertiary = Color(0xFF496581), onTertiary = Color.White,
    tertiaryContainer = Color(0xFFD1E5FF), onTertiaryContainer = Color(0xFF0A2E49),
    background = Color(0xFFF4F2FD), onBackground = Color(0xFF26243C),
    surface = Color(0xFFF4F2FD), onSurface = Color(0xFF26243C),
    surfaceVariant = Color(0xFFE9E6F5), onSurfaceVariant = Color(0xFF514E63), outline = Color(0xFF77718C),
    surfaceContainerLowest = Color.White, surfaceContainerLow = Color(0xFFF5F3FD),
    surfaceContainer = Color(0xFFEFEBF9), surfaceContainerHigh = Color(0xFFE9E5F5), surfaceContainerHighest = Color(0xFFE5E0F1),
)
private val DarkColors = darkColorScheme(
    primary = Color(0xFFC6BCFF), onPrimary = Color(0xFF292050),
    primaryContainer = Color(0xFF413578), onPrimaryContainer = Color(0xFFECE7FF),
    secondary = Color(0xFFC6C2DD), onSecondary = Color(0xFF20363A),
    secondaryContainer = Color(0xFF384F53), onSecondaryContainer = Color(0xFFD0E7EC),
    tertiary = Color(0xFFA6CAED), onTertiary = Color(0xFF10334D),
    tertiaryContainer = Color(0xFF2C4B66), onTertiaryContainer = Color(0xFFD1E5FF),
    background = Color(0xFF171622), onBackground = Color(0xFFE8E4F6),
    surface = Color(0xFF171622), onSurface = Color(0xFFE8E4F6),
    surfaceVariant = Color(0xFF3E4A4E), onSurfaceVariant = Color(0xFFBECDD1), outline = Color(0xFF89989D),
    surfaceContainerLowest = Color(0xFF0B1214), surfaceContainerLow = Color(0xFF201D30),
    surfaceContainer = Color(0xFF252235), surfaceContainerHigh = Color(0xFF263033), surfaceContainerHighest = Color(0xFF303B3E),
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
