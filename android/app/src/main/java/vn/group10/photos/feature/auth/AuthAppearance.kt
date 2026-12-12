package vn.group10.photos.feature.auth

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

@Composable
internal fun AuthScreenSurface(content: @Composable () -> Unit) {
    val dark = isSystemInDarkTheme()
    val colors = if (dark) darkColorScheme(
        primary = Color(0xFFC6BCFF), onPrimary = Color(0xFF292050),
        surface = Color(0xFF29273D), onSurface = Color(0xFFF0EDFF),
        surfaceVariant = Color(0xFF38354C), onSurfaceVariant = Color(0xFFCCC6E0),
        outline = Color(0xFF9187AE), outlineVariant = Color(0xFF514B66),
    ) else lightColorScheme(
        primary = Color(0xFF5743B3), onPrimary = Color.White,
        surface = Color(0xFFFCFBFF), onSurface = Color(0xFF27283F),
        surfaceVariant = Color(0xFFEAE5F7), onSurfaceVariant = Color(0xFF666580),
        outline = Color(0xFF9189AD), outlineVariant = Color(0xFFD8D4ED),
    )
    val background = if (dark) listOf(Color(0xFF171D2C), Color(0xFF262039))
        else listOf(Color(0xFFEDF7FC), Color(0xFFF0E8FC))
    MaterialTheme(colorScheme = colors) {
        CompositionLocalProvider(LocalContentColor provides colors.onSurface) {
            Box(Modifier.fillMaxSize().background(Brush.linearGradient(background))) { content() }
        }
    }
}

@Composable
internal fun AuthCard(modifier: Modifier = Modifier, content: @Composable ColumnScope.() -> Unit) {
    Surface(
        modifier = modifier.fillMaxWidth(), shape = RoundedCornerShape(28.dp),
        color = MaterialTheme.colorScheme.surface.copy(alpha = 0.88f),
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = 0.65f)),
    ) {
        Column(Modifier.padding(22.dp), verticalArrangement = Arrangement.spacedBy(18.dp), content = content)
    }
}

@Composable
internal fun AuthPrimaryButton(text: String, busy: Boolean, onClick: () -> Unit, enabled: Boolean = true) {
    Button(
        onClick = onClick, enabled = !busy && enabled,
        modifier = Modifier.fillMaxWidth().heightIn(min = 56.dp),
        shape = RoundedCornerShape(28.dp), contentPadding = PaddingValues(0.dp),
        colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
    ) {
        val brush = if (busy) Brush.linearGradient(listOf(Color.Transparent, Color.Transparent))
            else Brush.horizontalGradient(listOf(Color(0xFF2C609A), Color(0xFF5743B3)))
        Row(
            Modifier.fillMaxWidth().background(brush).padding(horizontal = 20.dp, vertical = 16.dp),
            horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically,
        ) {
            if (busy) {
                CircularProgressIndicator(Modifier.size(18.dp), strokeWidth = 2.dp)
                Spacer(Modifier.width(10.dp))
            }
            Text(text, color = if (busy) MaterialTheme.colorScheme.onSurface else Color.White, fontSize = 16.sp)
        }
    }
}
