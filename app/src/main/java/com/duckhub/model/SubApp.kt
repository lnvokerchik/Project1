package com.duckhub.model

import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.ui.graphics.vector.ImageVector

enum class SubApp(
    val id: String,
    val title: String,
    val emoji: String,
    val description: String,
    val icon: ImageVector,
    val category: DuckCategory,
) {
    QUACK_SCAN(
        id = "quack_scan",
        title = "QuackScan",
        emoji = "📸",
        description = "Сканируйте уток → цифровые коллекции",
        icon = Icons.Default.CameraAlt,
        category = DuckCategory.COLLECT,
    ),
    DUCK_GUIDES(
        id = "duck_guides",
        title = "DuckGuides",
        emoji = "🗺️",
        description = "AR-экскурсии с уткой-гидом",
        icon = Icons.Default.Explore,
        category = DuckCategory.EXPLORE,
    ),
    QUACK_FIT(
        id = "quack_fit",
        title = "QuackFit",
        emoji = "🏃",
        description = "Фитнес: утка крякает, если замедлились",
        icon = Icons.Default.DirectionsRun,
        category = DuckCategory.FITNESS,
    ),
    QUACK_POEM(
        id = "quack_poem",
        title = "QuackPoem",
        emoji = "✍️",
        description = "Сочиняйте стихи с уткой",
        icon = Icons.Default.Edit,
        category = DuckCategory.CREATIVE,
    ),
    DUCK_SPRINT(
        id = "duck_sprint",
        title = "DuckSprint",
        emoji = "📋",
        description = "Agile-доска: задачи перемещают утки",
        icon = Icons.Default.Dashboard,
        category = DuckCategory.PRODUCTIVITY,
    ),
    QUACK_HISTORY(
        id = "quack_history",
        title = "QuackHistory",
        emoji = "📜",
        description = "История от лица утки-путешественницы",
        icon = Icons.Default.MenuBook,
        category = DuckCategory.LEARN,
    ),
    DUCK_TINDER(
        id = "duck_tinder",
        title = "DuckTinder",
        emoji = "💛",
        description = "Свайпайте уток вместо людей",
        icon = Icons.Default.Favorite,
        category = DuckCategory.FUN,
    ),
    DUCK_WEATHER(
        id = "duck_weather",
        title = "DuckWeather",
        emoji = "🌤️",
        description = "Прогноз погоды для пруда",
        icon = Icons.Default.WbSunny,
        category = DuckCategory.UTILITY,
    ),
    DUCK_NFT(
        id = "duck_nft",
        title = "DuckNFT",
        emoji = "🎨",
        description = "NFT-утки с уникальными атрибутами",
        icon = Icons.Default.Token,
        category = DuckCategory.COLLECT,
    ),
    QUACK_THERAPIST(
        id = "quack_therapist",
        title = "QuackTherapist",
        emoji = "💬",
        description = "Поплачься утке — эмоциональный выговор",
        icon = Icons.Default.Psychology,
        category = DuckCategory.WELLNESS,
    ),
    DUCK_MIND(
        id = "duck_mind",
        title = "DuckMind",
        emoji = "🧘",
        description = "Медитации: дыши, как утка в пруду",
        icon = Icons.Default.SelfImprovement,
        category = DuckCategory.WELLNESS,
    ),
    ANXIETY_QUACKER(
        id = "anxiety_quacker",
        title = "AnxietyQuacker",
        emoji = "😌",
        description = "Нажми на утку — смешной кряк",
        icon = Icons.Default.TouchApp,
        category = DuckCategory.WELLNESS,
    ),
    DUCK_LIST(
        id = "duck_list",
        title = "DuckList",
        emoji = "📈",
        description = "Привычки: утка подрастает с вами",
        icon = Icons.Default.CheckCircle,
        category = DuckCategory.FITNESS,
    ),
    QUACK_JOURNAL(
        id = "quack_journal",
        title = "QuackJournal",
        emoji = "🎙️",
        description = "Голосовой дневник с анализом настроения",
        icon = Icons.Default.Mic,
        category = DuckCategory.CREATIVE,
    ),
    DUCK_DEBUG(
        id = "duck_debug",
        title = "DuckDebug",
        emoji = "🐛",
        description = "Резиновая утка для отладки кода",
        icon = Icons.Default.BugReport,
        category = DuckCategory.DEV,
    ),
    DUCK_TUTOR(
        id = "duck_tutor",
        title = "DuckTutor",
        emoji = "🎓",
        description = "AI-утка объясняет алгоритмы с юмором",
        icon = Icons.Default.School,
        category = DuckCategory.LEARN,
    ),
    QUACK_TRACK(
        id = "quack_track",
        title = "QuackTrack",
        emoji = "🎮",
        description = "Задачи-игра: корми утку за баги",
        icon = Icons.Default.VideogameAsset,
        category = DuckCategory.PRODUCTIVITY,
    ),
    DUCK_PAIR(
        id = "duck_pair",
        title = "DuckPair",
        emoji = "👥",
        description = "Парное программирование с анимированной уткой",
        icon = Icons.Default.Group,
        category = DuckCategory.DEV,
    ),
    CODE_QUACK(
        id = "code_quack",
        title = "CodeQuack",
        emoji = "🗣️",
        description = "Голосовой ассистент-утка для кода",
        icon = Icons.Default.RecordVoiceOver,
        category = DuckCategory.DEV,
    );

    companion object {
        val all = entries.toList()
        fun fromId(id: String): SubApp? = entries.find { it.id == id }
    }
}

enum class DuckCategory(val label: String) {
    COLLECT("Коллекции"),
    EXPLORE("Исследования"),
    FITNESS("Фитнес"),
    CREATIVE("Творчество"),
    PRODUCTIVITY("Продуктивность"),
    LEARN("Обучение"),
    FUN("Развлечения"),
    UTILITY("Утилиты"),
    WELLNESS("Здоровье"),
    DEV("Разработка"),
}
