package com.duckhub.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color

val DuckYellow = Color(0xFFFFD54F)
val DuckOrange = Color(0xFFFF9800)
val PondBlue = Color(0xFF0288D1)
val PondDark = Color(0xFF01579B)
val HubBackground = Color(0xFFFFF8E1)
val DuckBeak = Color(0xFFFF5722)

private val LightColors = lightColorScheme(
    primary = DuckOrange,
    onPrimary = Color.White,
    secondary = PondBlue,
    onSecondary = Color.White,
    tertiary = DuckYellow,
    background = HubBackground,
    onBackground = Color(0xFF3E2723),
    surface = Color.White,
    onSurface = Color(0xFF3E2723),
    primaryContainer = DuckYellow,
    onPrimaryContainer = Color(0xFF4E342E),
)

private val DarkColors = darkColorScheme(
    primary = DuckYellow,
    onPrimary = Color(0xFF3E2723),
    secondary = PondBlue,
    background = Color(0xFF1A237E),
    surface = Color(0xFF283593),
)

@Composable
fun DuckHubTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = LightColors,
        content = content,
    )
}
