package com.duckhub.ui.apps

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.duckhub.ui.components.*
import com.duckhub.ui.theme.DuckYellow

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DuckSprintScreen(onBack: () -> Unit) {
    val columns = remember {
        mutableStateListOf(
            SprintColumn("🦆 To Do", mutableListOf("Дизайн пруда", "Купить корм", "Починить крыло")),
            SprintColumn("🏊 In Progress", mutableListOf("Sprint planning")),
            SprintColumn("🎉 Done", mutableListOf("Утренний кряк", "Code review")),
        )
    }

    DuckAppScaffold(title = "DuckSprint", emoji = "📋", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
        ) {
            DuckInfoText("Agile-доска: утки перемещают задачи между колонками")
            Spacer(Modifier.height(12.dp))
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                columns.forEachIndexed { colIndex, column ->
                    Column(
                        modifier = Modifier
                            .weight(1f)
                            .clip(RoundedCornerShape(12.dp))
                            .background(DuckYellow.copy(alpha = 0.2f))
                            .padding(8.dp),
                    ) {
                        Text(column.title, fontWeight = FontWeight.Bold, modifier = Modifier.padding(bottom = 8.dp))
                        column.tasks.forEachIndexed { taskIndex, task ->
                            Card(
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(vertical = 4.dp),
                                onClick = {
                                    if (colIndex < columns.size - 1) {
                                        val task = columns[colIndex].tasks.removeAt(taskIndex)
                                        columns[colIndex + 1].tasks.add(task)
                                    }
                                },
                            ) {
                                Text(task, modifier = Modifier.padding(8.dp), style = MaterialTheme.typography.bodySmall)
                            }
                        }
                    }
                }
            }
            Spacer(Modifier.height(12.dp))
            Text("Нажмите на задачу, чтобы утка перенесла её →", style = MaterialTheme.typography.bodySmall)
        }
    }
}

private data class SprintColumn(val title: String, val tasks: MutableList<String>)

@Composable
fun QuackTrackScreen(onBack: () -> Unit) {
    var hunger by remember { mutableIntStateOf(50) }
    var bugs by remember { mutableStateOf(listOf("NullPointer в Pond.java", "Утечка памяти в QuackService")) }
    var fixed by remember { mutableIntStateOf(0) }

    DuckAppScaffold(title = "QuackTrack", emoji = "🎮", onBack = onBack) { padding ->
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
                        .padding(16.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Text("🦆 Голод: $hunger%", fontWeight = FontWeight.Bold)
                    LinearProgressIndicator(
                        progress = { hunger / 100f },
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(vertical = 8.dp),
                    )
                    Text("Исправлено багов: $fixed")
                }
            }

            Text("Активные баги:", fontWeight = FontWeight.Bold)
            bugs.forEach { bug ->
                DuckCard {
                    Row(
                        Modifier
                            .fillMaxWidth()
                            .padding(12.dp),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Text(bug, modifier = Modifier.weight(1f), style = MaterialTheme.typography.bodySmall)
                        Button(
                            onClick = {
                                hunger = (hunger - 15).coerceAtLeast(0)
                                fixed++
                            },
                            contentPadding = PaddingValues(horizontal = 12.dp, vertical = 4.dp),
                        ) {
                            Text("🍞 Покормить")
                        }
                    }
                }
            }

            if (hunger <= 10) {
                QuackBubble("Утка сыта и счастлива! Отличная работа, разработчик!")
            }
        }
    }
}
