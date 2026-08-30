package com.duckhub.ui.apps

import androidx.compose.foundation.background
import androidx.compose.foundation.gestures.detectHorizontalDragGestures
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.duckhub.ui.components.*
import com.duckhub.ui.theme.DuckYellow
import com.duckhub.ui.theme.PondBlue
import kotlin.math.abs
import kotlin.random.Random

@Composable
fun DuckGuidesScreen(onBack: () -> Unit) {
    val locations = listOf(
        "Красная площадь" to "Утка рассказывает о кремлёвских стенах...",
        "Эйфелева башня" to "Quack! Эйфель построили за 2 года — быстрее, чем я плаваю!",
        "Колизей" to "Здесь гладиаторы сражались. Я бы предпочёл пруд.",
        "Тадж-Махал" to "Мраморный дворец любви. Утка одобряет романтику.",
    )
    var selected by remember { mutableIntStateOf(0) }

    DuckAppScaffold(title = "DuckGuides", emoji = "🗺️", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(180.dp)
                    .clip(RoundedCornerShape(16.dp))
                    .background(PondBlue.copy(0.2f)),
                contentAlignment = Alignment.Center,
            ) {
                Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text("🦆👓", fontSize = 48.sp)
                    Text("AR-гид активен", fontWeight = FontWeight.Bold)
                    Text(locations[selected].first, style = MaterialTheme.typography.titleMedium)
                }
            }
            QuackBubble(locations[selected].second)
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                DuckButton(
                    text = "← Место",
                    modifier = Modifier.weight(1f),
                    onClick = { selected = (selected - 1 + locations.size) % locations.size },
                )
                DuckButton(
                    text = "Место →",
                    modifier = Modifier.weight(1f),
                    onClick = { selected = (selected + 1) % locations.size },
                )
            }
        }
    }
}

@Composable
fun DuckTinderScreen(onBack: () -> Unit) {
    val ducks = remember {
        listOf(
            TinderDuck("Маргарет", 24, "Люблю пруды и закаты", "🦆💕"),
            TinderDuck("Крякер", 22, "Ищу утку мечты для совместного плавания", "🦆😎"),
            TinderDuck("Боб", 26, "Программист-утка, debug by day", "🦆💻"),
            TinderDuck("Пенelope", 23, "Йога и медитация на воде", "🦆🧘"),
        )
    }
    var index by remember { mutableIntStateOf(0) }
    var matches by remember { mutableIntStateOf(0) }

    DuckAppScaffold(title = "DuckTinder", emoji = "💛", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            if (index < ducks.size) {
                val duck = ducks[index]
                Card(
                    modifier = Modifier
                        .fillMaxWidth()
                        .weight(1f)
                        .pointerInput(Unit) {
                            detectHorizontalDragGestures { _, dragAmount ->
                                if (abs(dragAmount) > 80) {
                                    if (dragAmount > 0) matches++
                                    index++
                                }
                            }
                        },
                    elevation = CardDefaults.cardElevation(8.dp),
                ) {
                    Column(
                        modifier = Modifier
                            .fillMaxSize()
                            .background(DuckYellow.copy(0.3f))
                            .padding(24.dp),
                        verticalArrangement = Arrangement.Center,
                        horizontalAlignment = Alignment.CenterHorizontally,
                    ) {
                        Text(duck.emoji, fontSize = 80.sp)
                        Text(duck.name, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                        Text("${duck.age} лет", style = MaterialTheme.typography.bodyLarge)
                        Spacer(Modifier.height(16.dp))
                        Text(duck.bio, style = MaterialTheme.typography.bodyMedium)
                    }
                }
                Text("Свайп вправо = ❤️  •  Свайп влево = ✖️")
                Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                    OutlinedButton(onClick = { index++ }) { Text("✖️ Пропустить") }
                    Button(onClick = { matches++; index++ }) { Text("❤️ Кряк!") }
                }
            } else {
                DuckMascot(size = 120)
                Text("Больше уток нет!", fontWeight = FontWeight.Bold, fontSize = 20.sp)
                Text("Матчей: $matches 🎉")
            }
        }
    }
}

private data class TinderDuck(val name: String, val age: Int, val bio: String, val emoji: String)

@Composable
fun DuckWeatherScreen(onBack: () -> Unit) {
    val forecasts = remember {
        listOf(
            WeatherDay("Сегодня", "☀️", 22, "Идеально для прогулки утки"),
            WeatherDay("Завтра", "🌧️", 15, "Возьмите зонт — утка не промокнет, а вы да"),
            WeatherDay("Послезавтра", "⛅", 19, "Переменная облачность над прудом"),
            WeatherDay("Через 3 дня", "🌩️", 14, "Гром крякает громче утки!"),
        )
    }

    DuckAppScaffold(title = "DuckWeather", emoji = "🌤️", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            DuckCard {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Text("🦆 Москва", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                    Text("${forecasts[0].emoji} ${forecasts[0].temp}°C", fontSize = 48.sp)
                    Text(forecasts[0].desc)
                }
            }
            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(forecasts.drop(1)) { day ->
                    DuckCard {
                        Row(
                            Modifier
                                .fillMaxWidth()
                                .padding(16.dp),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            Text(day.label, fontWeight = FontWeight.Medium)
                            Text(day.emoji, fontSize = 24.sp)
                            Text("${day.temp}°C")
                        }
                    }
                }
            }
        }
    }
}

private data class WeatherDay(val label: String, val emoji: String, val temp: Int, val desc: String)
