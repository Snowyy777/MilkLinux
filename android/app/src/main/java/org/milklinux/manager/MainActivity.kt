package org.milklinux.manager

import android.app.Activity
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import android.widget.*

class MainActivity : Activity() {
    private val permission = "com.termux.permission.RUN_COMMAND"
    private lateinit var instance: EditText
    private lateinit var message: TextView

    override fun onCreate(saved: Bundle?) {
        super.onCreate(saved)
        val pad = (20 * resources.displayMetrics.density).toInt()
        val column = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(pad, pad, pad, pad)
        }
        setContentView(ScrollView(this).apply { addView(column) })
        column.addView(TextView(this).apply { text = "MilkLinux"; textSize = 32f })
        message = TextView(this).apply { setText(R.string.notice); textSize = 15f }
        column.addView(message)
        instance = EditText(this).apply { setText("full"); setHint(R.string.instance); isSingleLine = true }
        column.addView(instance)
        fun button(id: Int, click: () -> Unit) {
            column.addView(Button(this).apply { setText(id); setOnClickListener { click() } })
        }
        button(R.string.connect) { requestPermissions(arrayOf(permission), 1) }
        button(R.string.list) { runMilk("list") }
        button(R.string.login) { runMilk("login") }
        button(R.string.sessions) { runMilk("sessions") }
        button(R.string.info) { runMilk("info") }
        button(R.string.desktop) { runMilk("desktop", "openbox") }
        button(R.string.stop) { runMilk("desktop", "stop") }
        button(R.string.profiles) { runMilk("profile", "list") }
        button(R.string.logs) { runMilk("logs") }
        button(R.string.integration) { runMilk("android", "status") }
        button(R.string.doctor) { runMilk("doctor") }
        button(R.string.docs) {
            val page = Uri.parse("https://github.com/Snowyy777/MilkLinux#readme")
            runCatching { startActivity(Intent(Intent.ACTION_VIEW, page)) }
                .onFailure { message.text = page.toString() }
        }
    }

    private fun runMilk(vararg args: String) {
        val name = instance.text.toString()
        if (!name.matches(Regex("[a-z0-9][a-z0-9_-]{0,31}"))) {
            message.setText(R.string.instance)
            return
        }
        if (checkSelfPermission(permission) != PackageManager.PERMISSION_GRANTED) {
            message.setText(R.string.notice)
            return
        }
        // No intent extras from other apps, scripts or shell text.
        val argv = args.toMutableList()
        if (args.first() != "list") argv.addAll(1, listOf("--name", name))
        try {
            val files = packageManager.getApplicationInfo("com.termux", 0).dataDir + "/files"
            val work = "$files/home/MilkLinux"
            val request = Intent("com.termux.RUN_COMMAND").apply {
                setClassName("com.termux", "com.termux.app.RunCommandService")
                putExtra("com.termux.RUN_COMMAND_PATH", "$files/usr/bin/python")
                putExtra("com.termux.RUN_COMMAND_WORKDIR", work)
                putExtra("com.termux.RUN_COMMAND_ARGUMENTS", (listOf("$work/milk") + argv).toTypedArray())
                putExtra("com.termux.RUN_COMMAND_BACKGROUND", false)
                putExtra("com.termux.RUN_COMMAND_SESSION_ACTION", "0")
            }
            message.setText(if (startService(request) == null) R.string.failed else R.string.sent)
        } catch (_: Exception) { message.setText(R.string.failed) }
    }
}
