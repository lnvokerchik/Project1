package com.duckhub.ui.apps

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.duckhub.ui.components.*
import com.duckhub.ui.theme.DuckYellow
import kotlin.random.Random

private val duckNames = listOf("Кряксон", "Утка-Босс", "ПondMaster", "Жёлтый Боб", "Quackzilla", "Резинка")

@Composable
fun QuackScanScreen(onBack: () -> Unit) {
    var scanned by remember { mutableStateOf(listOf<String>()) }
    var scanning by remember { mutableStateOf(false) }

    DuckAppScaffold(title = "QuackScan", emoji = "📸", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.spacedBy(16.dp),
        ) {
            DuckMascot(size = 100)
            DuckInfoText("Наведите камеру на резиновую утку и добавьте её в коллекцию")

            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .height(200.dp)
                    .clip(RoundedCornerShape(16.dp))
                    .background(DuckYellow.copy(alpha = 0.3f)),
                contentAlignment = Alignment.Center,
            ) {
                Text(if (scanning) "🔍 Сканирование..." else "📷 Область камеры", fontSize = 24.sp)
            }

            DuckButton(
                text = if (scanning) "Сканирую..." else "Сканировать утку",
                enabled = !scanning,
                onClick = {
                    scanning = true
                    val newDuck = "🦆 ${duckNames.random()} #${Random.nextInt(100, 999)}"
                    scanned = scanned + newDuck
                    scanning = false
                },
            )

            if (scanned.isNotEmpty()) {
                Text("Моя коллекция (${scanned.size})", fontWeight = FontWeight.Bold)
                LazyRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    items(scanned) { duck ->
                        Surface(shape = RoundedCornerShape(12.dp), color = DuckYellow.copy(0.4f)) {
                            Text(duck, modifier = Modifier.padding(12.dp), fontSize = 13.sp)
                        }
                    }
                }
            }
        }
    }
}

@Composable
fun DuckNftScreen(onBack: () -> Unit) {
    val traits = listOf("Шляпа", "Очки", "Бант", "Корона", "Нinja", "Пират")
    var nftDucks by remember {
        mutableStateOf(
            List(3) { i ->
                NftDuck(
                    id = "#${1000 + i}",
                    name = duckNames[i % duckNames.size],
                    rarity = listOf("Common", "Rare", "Legendary").random(),
                    traits = traits.shuffled().take(3),
                )
            },
        )
    }

    DuckAppScaffold(title = "DuckNFT", emoji = "🎨", onBack = onBack) { padding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
                .padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp),
        ) {
            DuckInfoText("Коллекция NFT-уток с уникальными атрибутами")
            DuckButton(text = "Сминтить новую утку") {
                nftDucks = nftDucks + NftDuck(
                    id = "#${Random.nextInt(10000, 99999)}",
                    name = duckNames.random(),
                    rarity = listOf("Common", "Rare", "Epic", "Legendary").random(),
                    traits = traits.shuffled().take(Random.nextInt(2, 4)),
                )
            }
            nftDucks.reversed().forEach { duck ->
                DuckCard {
                    Column(Modifier.padding(16.dp)) {
                        Row(
                            Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                        ) {
                            Text("🦆 ${duck.name}", fontWeight = FontWeight.Bold)
                            Surface(shape = CircleShape, color = rarityColor(duck.rarity)) {
                                Text(
                                    duck.rarity,
                                    modifier = Modifier.padding(horizontal = 8.dp, vertical = 4.dp),
                                    style = MaterialTheme.typography.labelSmall,
                                )
                            }
                        }
                        Text(duck.id, style = MaterialTheme.typography.bodySmall)
                        Text("Атрибуты: ${duck.traits.joinToString(", ")}")
                    }
                }
            }
        }
    }
}

private data class NftDuck(val id: String, val name: String, val rarity: String, val traits: List<String>)

@Composable
private fun rarityColor(rarity: String) = when (rarity) {
    "Legendary" -> DuckYellow
    "Epic" -> MaterialTheme.colorScheme.secondary.copy(0.3f)
    "Rare" -> MaterialTheme.colorScheme.primary.copy(0.3f)
    else -> MaterialTheme.colorScheme.surfaceVariant
}
