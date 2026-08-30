package com.duckhub.ui.apps

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.duckhub.ui.components.*
import com.duckhub.ui.theme.DuckOrange
import kotlinx.coroutines.delay

@Composable
fun QuackFitScreen(onBack: () -> Unit) {
    var running by remember { mutableStateOf(false) }
    var pace by remember { mutableFloatStateOf(6.5f) }
    var seconds by remember { mutableIntStateOf(0) }
    var quacked by remember { mutableStateOf(false) }

    LaunchedEffect(running) {
        while (running) {
            delay(1000)
            seconds++
            pace = (5.5f + (seconds % 10) * 0.3f)
            if (pace > 7.5f && !quacked) quacked = true
        }
    }

    DuckAppScaffold(title = "QuackFit", emoji = "🏃", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            DuckMascot(size = 90)
            Text("Пробежка с уткой", fontWeight = FontWeight.Bold, fontSize = 20.sp)

            DuckCard {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Text("⏱ ${seconds / 60}:${"%02d".format(seconds % 60)}", fontSize = 36.sp, fontWeight = FontWeight.Bold)
                    Text("Темп: ${"%.1f".format(pace)} мин/км")
                    if (quacked) {
                        Spacer(Modifier.height(8.dp))
                        Surface(shape = RoundedCornerShape(8.dp), color = DuckOrange.copy(0.3f)) {
                            Text("🦆 КРЯ-КРЯ! Ускорься!", modifier = Modifier.padding(8.dp), fontWeight = FontWeight.Bold)
                        }
                    }
                }
            }

            DuckButton(text = if (running) "Остановить" else "Начать пробежку") {
                running = !running
                if (!running) {
                    seconds = 0
                    quacked = false
                }
            }
        }
    }
}

@Composable
fun DuckListScreen(onBack: () -> Unit) {
    val habits = remember {
        mutableStateListOf(
            Habit("Утренняя зарядка", 3, 7),
            Habit("Пить воду", 5, 7),
            Habit("Читать 20 мин", 2, 7),
            Habit("Медитация", 4, 7),
        )
    }

    DuckAppScaffold(title = "DuckList", emoji = "📈", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            val growth = habits.sumOf { it.streak } / habits.size
            DuckCard {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(16.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Text("Размер утки: ${"🦆".repeat(1 + growth.coerceAtMost(5))}", fontSize = (24 + growth * 4).sp)
                    Text("Утка растёт с вашими привычками!", style = MaterialTheme.typography.bodySmall)
                }
            }

            habits.forEachIndexed { i, habit ->
                DuckCard {
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .padding(16.dp),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Column(Modifier.weight(1f)) {
                            Text(habit.name, fontWeight = FontWeight.Medium)
                            Text("Серия: ${habit.streak}/${habit.goal} дней", style = MaterialTheme.typography.bodySmall)
                            LinearProgressIndicator(
                                progress = { habit.streak.toFloat() / habit.goal },
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(top = 4.dp),
                            )
                        }
                        Checkbox(
                            checked = habit.doneToday,
                            onCheckedChange = { checked ->
                                habits[i] = habit.copy(
                                    doneToday = checked,
                                    streak = if (checked) habit.streak + 1 else habit.streak,
                                )
                            },
                        )
                    }
                }
            }
        }
    }
}

private data class Habit(val name: String, val streak: Int, val goal: Int, val doneToday: Boolean = false)
