package com.duckhub.navigation

import androidx.compose.runtime.Composable
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import com.duckhub.model.SubApp
import com.duckhub.ui.apps.*
import com.duckhub.ui.hub.HubScreen

object Routes {
    const val HUB = "hub"
    fun subApp(id: String) = "app/$id"
}

@Composable
fun DuckHubNavigation(
    importedFileName: String?,
    onDismissImport: () -> Unit,
    navController: NavHostController = rememberNavController(),
) {
    NavHost(navController = navController, startDestination = Routes.HUB) {
        composable(Routes.HUB) {
            HubScreen(
                importedFileName = importedFileName,
                onAppClick = { app ->
                    navController.navigate(Routes.subApp(app.id))
                },
                onDismissImport = onDismissImport,
            )
        }

        composable(Routes.subApp(SubApp.QUACK_SCAN.id)) {
            QuackScanScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.DUCK_GUIDES.id)) {
            DuckGuidesScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.QUACK_FIT.id)) {
            QuackFitScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.QUACK_POEM.id)) {
            QuackPoemScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.DUCK_SPRINT.id)) {
            DuckSprintScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.QUACK_HISTORY.id)) {
            QuackHistoryScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.DUCK_TINDER.id)) {
            DuckTinderScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.DUCK_WEATHER.id)) {
            DuckWeatherScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.DUCK_NFT.id)) {
            DuckNftScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.QUACK_THERAPIST.id)) {
            QuackTherapistScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.DUCK_MIND.id)) {
            DuckMindScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.ANXIETY_QUACKER.id)) {
            AnxietyQuackerScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.DUCK_LIST.id)) {
            DuckListScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.QUACK_JOURNAL.id)) {
            QuackJournalScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.DUCK_DEBUG.id)) {
            DuckDebugScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.DUCK_TUTOR.id)) {
            DuckTutorScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.QUACK_TRACK.id)) {
            QuackTrackScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.DUCK_PAIR.id)) {
            DuckPairScreen(onBack = { navController.popBackStack() })
        }
        composable(Routes.subApp(SubApp.CODE_QUACK.id)) {
            CodeQuackScreen(onBack = { navController.popBackStack() })
        }
    }
}
