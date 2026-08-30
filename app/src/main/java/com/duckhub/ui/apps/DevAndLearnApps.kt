package com.duckhub.ui.apps

import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.duckhub.ui.components.*

@Composable
fun DuckDebugScreen(onBack: () -> Unit) {
    var problem by remember { mutableStateOf("") }
    var conversation by remember { mutableStateOf(listOf<String>()) }

    val duckQuestions = listOf(
        "А что ты ожидал увидеть вместо этого?",
        "Когда ошибка появилась впервые?",
        "Что изменилось перед тем, как всё сломалось?",
        "Можешь воспроизвести это на минимальном примере?",
        "А логи что говорят? Утка любит логи.",
    )

    DuckAppScaffold(title = "DuckDebug", emoji = "🐛", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
        ) {
            DuckInfoText("Расскажи утке проблему — она задаст наводящие вопросы (метод резиновой утки)")

            LazyColumn(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                items(conversation) { msg ->
                    if (msg.startsWith("YOU:")) {
                        Surface(color = MaterialTheme.colorScheme.primaryContainer, shape = MaterialTheme.shapes.medium) {
                            Text(msg.removePrefix("YOU: "), modifier = Modifier.padding(12.dp))
                        }
                    } else {
                        QuackBubble(msg.removePrefix("DUCK: "))
                    }
                }
            }

            OutlinedTextField(
                value = problem,
                onValueChange = { problem = it },
                modifier = Modifier.fillMaxWidth(),
                placeholder = { Text("Опиши баг...") },
                minLines = 2,
            )
            Spacer(Modifier.height(8.dp))
            DuckButton(text = "Спросить утку") {
                if (problem.isNotBlank()) {
                    conversation = conversation + "YOU: $problem" + "DUCK: ${duckQuestions.random()}"
                    problem = ""
                }
            }
        }
    }
}

@Composable
fun DuckTutorScreen(onBack: () -> Unit) {
    val lessons = listOf(
        "Бинарный поиск" to "Представь пруд. Утка ищет хлеб: делит пруд пополам — O(log n), не O(n)!",
        "Рекурсия" to "Утка смотрит в зеркало и видит утку, которая смотрит в зеркало... базовый случай — когда зеркало упало.",
        "HashMap" to "Каждой утке — уникальный номер на лапке. O(1) поиск — быстрее, чем кряк!",
        "Big O" to "O(n) — перебрать всех уток в пруду. O(1) — знать, где твоя утка, заглянув в блокнот.",
    )
    var selected by remember { mutableIntStateOf(0) }

    DuckAppScaffold(title = "DuckTutor", emoji = "🎓", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            Text("AI-утка объясняет алгоритмы", fontWeight = FontWeight.Bold)
            LazyColumn(verticalArrangement = Arrangement.spacedBy(8.dp), modifier = Modifier.weight(1f)) {
                items(lessons.size) { i ->
                    val (topic, explanation) = lessons[i]
                    DuckCard {
                        Column(Modifier.padding(16.dp)) {
                            Text(topic, fontWeight = FontWeight.Bold)
                            if (selected == i) {
                                Spacer(Modifier.height(8.dp))
                                QuackBubble(explanation)
                            }
                        }
                    }
                }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                lessons.forEachIndexed { i, (topic, _) ->
                    FilterChip(
                        selected = selected == i,
                        onClick = { selected = i },
                        label = { Text(topic, style = MaterialTheme.typography.labelSmall) },
                    )
                }
            }
        }
    }
}

@Composable
fun DuckPairScreen(onBack: () -> Unit) {
    var code by remember { mutableStateOf("fun quack() {\n  // TODO: implement\n}") }
    var duckTip by remember { mutableStateOf("Привет! Я твой напарник-утка. Начнём парное программирование!") }

    val tips = listOf(
        "Может, стоит добавить проверку на null?",
        "Отличное имя функции! Очень... крякающее.",
        "А если использовать when вместо if-else?",
        "Я бы добавила комментарий — будущая утка скажет спасибо.",
        "Выглядит solid! Можно коммитить 🦆",
    )

    DuckAppScaffold(title = "DuckPair", emoji = "👥", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            QuackBubble(duckTip)
            OutlinedTextField(
                value = code,
                onValueChange = { code = it },
                modifier = Modifier
                    .fillMaxWidth()
                    .weight(1f),
                textStyle = LocalTextStyle.current.copy(fontFamily = FontFamily.Monospace, fontSize = 14.sp),
            )
            DuckButton(text = "Спросить совета у утки") {
                duckTip = tips.random()
            }
        }
    }
}

@Composable
fun CodeQuackScreen(onBack: () -> Unit) {
    var listening by remember { mutableStateOf(false) }
    var transcript by remember { mutableStateOf("") }
    var generatedCode by remember { mutableStateOf("") }

    val voiceSamples = listOf(
        "создай функцию quack" to "fun quack(): String = \"Кря-кря!\"",
        "цикл от одного до десяти" to "for (i in 1..10) {\n    println(i)\n}",
        "data class утка" to "data class Duck(val name: String, val age: Int)",
    )

    DuckAppScaffold(title = "CodeQuack", emoji = "🗣️", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            DuckInfoText("Голосовой ассистент-утка для написания кода")

            DuckButton(text = if (listening) "⏹ Стоп" else "🎤 Говорить") {
                if (listening) {
                    val sample = voiceSamples.random()
                    transcript = sample.first
                    generatedCode = sample.second
                }
                listening = !listening
            }

            if (listening) {
                QuackBubble("Слушаю... говорите код вслух!")
            }

            if (transcript.isNotEmpty()) {
                Text("Распознано: \"$transcript\"", fontWeight = FontWeight.Medium)
            }

            if (generatedCode.isNotEmpty()) {
                DuckCard {
                    Text(
                        generatedCode,
                        modifier = Modifier.padding(16.dp),
                        fontFamily = FontFamily.Monospace,
                        fontSize = 14.sp,
                    )
                }
            }
        }
    }
}

@Composable
fun QuackHistoryScreen(onBack: () -> Unit) {
    val facts = listOf(
        1492 to "Кolumbus открыл Америку! Я бы открыл новый пруд — это тоже приключение.",
        1969 to "Люди высадились на Луну. Утки уже давно освоили пруды Земли.",
        776 to "Первые Олимпийские игры в Греции. Синхронное плавание — моя стихия!",
        1989 to "Падение Берлинской стены. Свобода — как открытый пруд без заборов.",
        2007 to "Первый iPhone. Утка тогда ещё была просто резиновой, без App Store.",
    )
    var index by remember { mutableIntStateOf(0) }

    DuckAppScaffold(title = "QuackHistory", emoji = "📜", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            DuckMascot(size = 90)
            Text("Утка-путешественница рассказывает:", fontWeight = FontWeight.Bold)

            DuckCard {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally,
                ) {
                    Text("${facts[index].first} год", fontSize = 32.sp, fontWeight = FontWeight.Bold)
                    Spacer(Modifier.height(12.dp))
                    Text(facts[index].second, style = MaterialTheme.typography.bodyLarge)
                }
            }

            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                DuckButton(
                    text = "← Раньше",
                    modifier = Modifier.weight(1f),
                    onClick = { index = (index - 1 + facts.size) % facts.size },
                )
                DuckButton(
                    text = "Позже →",
                    modifier = Modifier.weight(1f),
                    onClick = { index = (index + 1) % facts.size },
                )
            }
        }
    }
}
