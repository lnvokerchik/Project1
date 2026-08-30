package com.duckhub.ui.apps

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.duckhub.ui.components.*
import kotlin.random.Random

@Composable
fun QuackPoemScreen(onBack: () -> Unit) {
    var line1 by remember { mutableStateOf("") }
    var line2 by remember { mutableStateOf("") }
    var line3 by remember { mutableStateOf("") }
    var poem by remember { mutableStateOf<String?>(null) }

    DuckAppScaffold(title = "QuackPoem", emoji = "✍️", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            DuckInfoText("Напишите три строки — утка превратит их в стих")

            OutlinedTextField(value = line1, onValueChange = { line1 = it }, label = { Text("Строка 1") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = line2, onValueChange = { line2 = it }, label = { Text("Строка 2") }, modifier = Modifier.fillMaxWidth())
            OutlinedTextField(value = line3, onValueChange = { line3 = it }, label = { Text("Строка 3") }, modifier = Modifier.fillMaxWidth())

            DuckButton(text = "Сочинить кряк-стих") {
                poem = """
                    |🦆 ${line1.ifBlank { "В пруду утка плыла" }}
                    |   ${line2.ifBlank { "Крякала, как могла" }}
                    |   ${line3.ifBlank { "И счастлива была" }}
                    |   — QuackPoem™
                """.trimMargin()
            }

            poem?.let {
                DuckCard {
                    Text(it, modifier = Modifier.padding(16.dp), lineHeight = 24.sp)
                }
            }
        }
    }
}

@Composable
fun QuackJournalScreen(onBack: () -> Unit) {
    var recording by remember { mutableStateOf(false) }
    var entries by remember { mutableStateOf(listOf<JournalEntry>()) }
    val moods = listOf("😊 Радость", "😌 Спокойствие", "😔 Грусть", "😤 Стресс", "🤩 Восторг")

    DuckAppScaffold(title = "QuackJournal", emoji = "🎙️", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            DuckInfoText("Расскажите утке о дне — она проанализирует настроение")

            DuckButton(text = if (recording) "⏹ Остановить запись" else "🎙️ Начать запись") {
                if (recording) {
                    entries = listOf(
                        JournalEntry(
                            text = "Запись дня #${entries.size + 1}",
                            mood = moods.random(),
                            analysis = listOf(
                                "Утка слышит позитив в вашем голосе!",
                                "Похоже, сегодня был насыщенный день.",
                                "Рекомендую вечернюю медитацию с DuckMind.",
                                "Вы звучите уверенно — отличная энергия!",
                            ).random(),
                        ),
                    ) + entries
                }
                recording = !recording
            }

            if (recording) {
                QuackBubble("Слушаю внимательно... рассказывайте 🎧")
            }

            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                items(entries) { entry ->
                    DuckCard {
                        Column(Modifier.padding(16.dp)) {
                            Row(
                                Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.SpaceBetween,
                            ) {
                                Text(entry.text, fontWeight = FontWeight.Bold)
                                Text(entry.mood)
                            }
                            Spacer(Modifier.height(8.dp))
                            Text("🦆 ${entry.analysis}", style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            }
        }
    }
}

private data class JournalEntry(val text: String, val mood: String, val analysis: String)
