package com.v2ray.ang.debug

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import com.v2ray.ang.AppConfig
import com.v2ray.ang.BuildConfig
import com.v2ray.ang.core.CoreConfigManager
import com.v2ray.ang.handler.MmkvManager
import com.v2ray.ang.tailscale.TailscaleManager
import java.io.File

/**
 * Debug-only configuration hook used by the local integration test harness.
 * It is compiled only into debug variants (src/debug) and never into releases.
 */
class TailscaleDebugReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        if (!BuildConfig.DEBUG) return
        if (intent.getBooleanExtra("clear", false)) {
            MmkvManager.encodeSettings(AppConfig.PREF_TAILSCALE_CONTROL_URL, "")
            MmkvManager.encodeSettings(AppConfig.PREF_TAILSCALE_AUTH_KEY, "")
            MmkvManager.encodeSettings(AppConfig.PREF_TAILSCALE_HOSTNAME, "")
            MmkvManager.encodeSettings(AppConfig.PREF_TAILSCALE_EXIT_NODE, "")
        }
        intent.getStringExtra("control")?.let {
            MmkvManager.encodeSettings(AppConfig.PREF_TAILSCALE_CONTROL_URL, it.trim())
        }
        intent.getStringExtra("authkey")?.let {
            MmkvManager.encodeSettings(AppConfig.PREF_TAILSCALE_AUTH_KEY, it.trim())
        }
        intent.getStringExtra("hostname")?.let {
            MmkvManager.encodeSettings(AppConfig.PREF_TAILSCALE_HOSTNAME, it.trim())
        }
        intent.getStringExtra("exitnode")?.let {
            MmkvManager.encodeSettings(AppConfig.PREF_TAILSCALE_EXIT_NODE, it.trim())
        }
        var report = buildString {
            appendLine("enabled=${MmkvManager.decodeSettingsBool(AppConfig.PREF_TAILSCALE_ENABLED, false)}")
            appendLine("control=${MmkvManager.decodeSettingsString(AppConfig.PREF_TAILSCALE_CONTROL_URL)}")
            appendLine("authkey=${MmkvManager.decodeSettingsString(AppConfig.PREF_TAILSCALE_AUTH_KEY)}")
            appendLine("hostname=${MmkvManager.decodeSettingsString(AppConfig.PREF_TAILSCALE_HOSTNAME)}")
        }
        File(context.filesDir, "debug_tailscale_config.txt").writeText(report)

        if (intent.getBooleanExtra("probe", false)) {
            Thread {
                val probe = buildString {
                    appendLine("running=${TailscaleManager.isStarted()}")
                    appendLine("lookup=${TailscaleManager.lookup("testpeer.test.local")}")
                    appendLine("dns=${TailscaleManager.probeDns("testpeer.test.local")}")
                    appendLine("status=${TailscaleManager.rawStatusJson()}")
                    appendLine("logs=")
                    appendLine(TailscaleManager.logs().takeLast(12000))
                }
                File(context.filesDir, "debug_tailscale_probe.txt").writeText(probe)
            }.start()
        }
        if (intent.getBooleanExtra("config", false)) {
            Thread {
                try {
                    val guid = MmkvManager.getSelectServer().orEmpty()
                    val result = CoreConfigManager.getV2rayConfig(context, guid)
                    File(context.filesDir, "debug_v2ray_config.json").writeText(result.content)
                } catch (t: Throwable) {
                    File(context.filesDir, "debug_v2ray_config.json").writeText("error: ${t.message}")
                }
            }.start()
        }
    }
}
