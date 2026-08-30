package com.duckhub

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import com.duckhub.navigation.DuckHubNavigation
import com.duckhub.ui.theme.DuckHubTheme

class MainActivity : ComponentActivity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()

        val initialImport = extractFileName(intent)

        setContent {
            DuckHubTheme {
                var importedFile by rememberSaveable { mutableStateOf(initialImport) }

                DuckHubNavigation(
                    importedFileName = importedFile,
                    onDismissImport = { importedFile = null },
                )
            }
        }
    }

    override fun onNewIntent(intent: Intent) {
        super.onNewIntent(intent)
        setIntent(intent)
        extractFileName(intent)?.let { fileName ->
            // Re-create to show import banner when opened via file
            recreate()
        }
    }

    private fun extractFileName(intent: Intent?): String? {
        if (intent?.action != Intent.ACTION_VIEW) return null
        val uri: Uri = intent.data ?: return null
        return uri.lastPathSegment ?: uri.toString()
    }
}
