package org.mariocontra.nes

import android.annotation.SuppressLint
import android.os.Bundle
import android.view.View
import android.webkit.WebView
import android.webkit.WebViewClient
import android.webkit.WebSettings
import androidx.appcompat.app.AppCompatActivity
import java.io.File
import java.io.FileOutputStream

/**
 * MainActivity - offline shell for the bundled mario-contra player.
 *
 * The ROM lives in assets/rom/mario-contra.nes and is copied into the app's
 * private files dir on first launch (so the player can fetch() it), then the
 * WebView loads assets/web/index.html which runs the emulator player and the
 * on-screen controls. No network access is required or requested.
 */
class MainActivity : AppCompatActivity() {

    private lateinit var web: WebView

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        copyRomToFiles()
        web = WebView(this)
        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true
        web.settings.cacheMode = WebSettings.LOAD_NO_CACHE
        web.settings.allowFileAccess = true
        web.webViewClient = WebViewClient()
        web.loadUrl("file:///android_asset/web/index.html")
        setContentView(web)
        hideSystemBars()
    }

    /** assets/rom/mario-contra.nes -> filesDir/rom/mario-contra.nes */
    private fun copyRomToFiles() {
        val out = File(filesDir, "rom")
        out.mkdirs()
        val target = File(out, "mario-contra.nes")
        if (target.exists() && target.length() > 0) return
        assets.open("rom/mario-contra.nes").use { input ->
            FileOutputStream(target).use { output -> input.copyTo(output) }
        }
    }

    private fun hideSystemBars() {
        @Suppress("DEPRECATION")
        window.decorView.systemUiVisibility =
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or
            View.SYSTEM_UI_FLAG_FULLSCREEN or
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE
    }

    override fun onBackPressed() {
        // keep the game full screen; back only exits intentionally
        finish()
    }
}
