package com.duckhub.ui.apps

import androidx.compose.animation.core.*
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.scale
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.duckhub.ui.components.*
import com.duckhub.ui.theme.DuckYellow
import kotlinx.coroutines.delay

private val quackSounds = listOf("Кря!", "Кря-кря!", "Quack!", "🦆💨", "КВАК!", "Мягкий кряк...")

@Composable
fun QuackTherapistScreen(onBack: () -> Unit) {
    var message by remember { mutableStateOf("") }
    var chat by remember { mutableStateOf(listOf<Pair<Boolean, String>>()) }

    DuckAppScaffold(title = "QuackTherapist", emoji = "💬", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
        ) {
            DuckInfoText("Поплачься утке — она выслушает без осуждения")
            Spacer(Modifier.height(8.dp))

            LazyColumn(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                if (chat.isEmpty()) {
                    item { QuackBubble("Привет! Я здесь, чтобы выслушать. Расскажи, что на душе?") }
                }
                items(chat) { (isUser, text) ->
                    if (isUser) {
                        Surface(
                            shape = MaterialTheme.shapes.medium,
                            color = MaterialTheme.colorScheme.primaryContainer,
                            modifier = Modifier.fillMaxWidth(0.85f),
                        ) {
                            Text(text, modifier = Modifier.padding(12.dp))
                        }
                    } else {
                        QuackBubble(text)
                    }
                }
            }

            Row(verticalAlignment = Alignment.CenterVertically) {
                OutlinedTextField(
                    value = message,
                    onValueChange = { message = it },
                    modifier = Modifier.weight(1f),
                    placeholder = { Text("Напишите утке...") },
                )
                Spacer(Modifier.width(8.dp))
                DuckButton(
                    text = "→",
                    modifier = Modifier.width(56.dp),
                    onClick = {
                        if (message.isNotBlank()) {
                            chat = chat + (true to message)
                            chat = chat + (false to listOf(
                                "Утка кивает и понимает. Это нормально — так чувствуют многие.",
                                "Спасибо, что поделился. Ты сильнее, чем думаешь. 🦆",
                                "Иногда достаточно просто выговориться. Я рядом.",
                                "Предлагаю глубокий вдох... как утка перед нырянием.",
                            ).random())
                            message = ""
                        }
                    },
                )
            }
        }
    }
}

@Composable
fun DuckMindScreen(onBack: () -> Unit) {
    var meditating by remember { mutableStateOf(false) }
    var breathPhase by remember { mutableIntStateOf(0) }
    val phases = listOf("Вдох...", "Задержка...", "Выдох...", "Пауза...")

    LaunchedEffect(meditating) {
        while (meditating) {
            delay(4000)
            breathPhase = (breathPhase + 1) % phases.size
        }
    }

    val scale by animateFloatAsState(
        targetValue = if (meditating && breathPhase == 0) 1.2f else 1f,
        animationSpec = tween(4000),
        label = "breath",
    )

    DuckAppScaffold(title = "DuckMind", emoji = "🧘", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(24.dp),
        ) {
            Spacer(Modifier.height(32.dp))
            Box(
                modifier = Modifier.scale(scale),
                contentAlignment = Alignment.Center,
            ) {
                DuckMascot(size = 120)
            }

            Text(
                if (meditating) phases[breathPhase] else "Дыши... как утка в пруду",
                fontSize = 22.sp,
                fontWeight = FontWeight.Light,
            )

            DuckButton(text = if (meditating) "Завершить" else "Начать медитацию") {
                meditating = !meditating
                breathPhase = 0
            }

            if (meditating) {
                QuackBubble("Представь тёплый пруд... ты — утка... всё спокойно...")
            }
        }
    }
}

@Composable
fun AnxietyQuackerScreen(onBack: () -> Unit) {
    var quackCount by remember { mutableIntStateOf(0) }
    var lastQuack by remember { mutableStateOf("") }
    var scale by remember { mutableFloatStateOf(1f) }

    DuckAppScaffold(title = "AnxietyQuacker", emoji = "😌", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center,
        ) {
            DuckInfoText("Нажимай на утку — смешной кряк снимет тревогу")
            Spacer(Modifier.height(32.dp))

            Surface(
                modifier = Modifier
                    .size(180.dp)
                    .scale(scale)
                    .clickable {
                        quackCount++
                        lastQuack = quackSounds.random()
                        scale = 0.9f
                    },
                shape = CircleShape,
                color = DuckYellow,
            ) {
                Box(contentAlignment = Alignment.Center) {
                    Text("🦆", fontSize = 80.sp)
                }
            }

            LaunchedEffect(scale) {
                if (scale < 1f) {
                    delay(100)
                    scale = 1f
                }
            }

            Spacer(Modifier.height(24.dp))
            if (lastQuack.isNotEmpty()) {
                Text(lastQuack, fontSize = 28.sp, fontWeight = FontWeight.Bold)
            }
            Text("Кряков: $quackCount", style = MaterialTheme.typography.bodyLarge)
        }
    }
}
