# DuckHub 🦆

**DuckHub** — Android-приложение-хаб для Samsung (и любых Android-телефонов) с 19 подприложениями на тему резиновых уток.

## Подприложения

| Приложение | Описание |
|---|---|
| **QuackScan** | Сканируйте уток → цифровые коллекции |
| **DuckGuides** | AR-экскурсии с уткой-гидом |
| **QuackFit** | Фитнес: утка крякает, если замедлились |
| **QuackPoem** | Сочиняйте стихи |
| **DuckSprint** | Agile-доска с утками |
| **QuackHistory** | История от лица утки-путешественницы |
| **DuckTinder** | Свайпайте уток |
| **DuckWeather** | Прогноз погоды |
| **DuckNFT** | NFT-коллекция уток |
| **QuackTherapist** | Поплачься утке |
| **DuckMind** | Медитации «дыши, как утка в пруду» |
| **AnxietyQuacker** | Антитревога: нажми → смешной кряк |
| **DuckList** | Трекер привычек — утка растёт |
| **QuackJournal** | Голосовой дневник с анализом настроения |
| **DuckDebug** | Резиновая утка для отладки кода |
| **DuckTutor** | AI-утка объясняет алгоритмы |
| **QuackTrack** | Задачи-игра: корми утку за баги |
| **DuckPair** | Парное программирование с уткой |
| **CodeQuack** | Голосовой ассистент для кода |

## Установка на Samsung

### Способ 1: Открыть APK-файл (самый простой)

1. Соберите APK (см. раздел «Сборка») или скачайте готовый из Releases.
2. Скопируйте файл `DuckHub-release.apk` на телефон (USB, Telegram, Google Drive и т.д.).
3. На Samsung откройте **«Мои файлы»** → найдите APK → нажмите на файл.
4. Если система спросит — разрешите **«Установку из неизвестных источников»** для этого приложения.
5. Нажмите **«Установить»** — DuckHub появится на главном экране.

### Способ 2: ADB (для разработчиков)

```bash
adb install app/build/outputs/apk/release/app-release.apk
```

## Открытие файлов

DuckHub умеет принимать файлы через «Открыть с помощью»:

- **`.duck`** — файлы коллекций уток (JSON)
- **`.json`** — импорт данных

Просто нажмите на файл в «Мои файлы» Samsung → **Открыть** → **DuckHub**.

## Сборка

Требования: JDK 17+, Android SDK (API 35).

### Windows

```cmd
cd путь\к\Project1
.\gradlew.bat assembleRelease
```

Важно: на Windows используйте `.\gradlew.bat` (с точкой и слэшем), не `gradlew.bat`.

### Mac / Linux

```bash
chmod +x gradlew
./gradlew assembleRelease
```

APK будет здесь:
```
app/build/outputs/apk/release/app-release.apk
```

### Android Studio

1. Откройте папку проекта в Android Studio.
2. **Build → Build Bundle(s) / APK(s) → Build APK(s)**.
3. Установите APK на Samsung через USB или скопируйте файл.

## Технологии

- Kotlin + Jetpack Compose
- Material 3
- Navigation Compose
- minSdk 26 (Android 8.0+) — совместимо с Samsung Galaxy S8 и новее

## Структура

```
app/src/main/java/com/duckhub/
├── MainActivity.kt          # Точка входа, обработка файлов
├── model/SubApp.kt          # Список всех подприложений
├── navigation/              # Навигация хаба
├── ui/hub/HubScreen.kt      # Главный экран-хаб
├── ui/apps/                 # Экраны подприложений
└── ui/components/           # Общие UI-компоненты утки
```

---

*Кря-кря! 🦆*
