package org.milklinux.manager

import android.app.Activity
import android.app.PendingIntent
import android.os.Build
import java.util.UUID
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import android.widget.*

class MainActivity : Activity() {
    private val permission = "com.termux.permission.RUN_COMMAND"
    private lateinit var instance: AutoCompleteTextView
    private var callback: PendingIntent? = null
    private var requestId: String? = null
    private val timeout = Runnable {
        clearCallback()
        message.setText(R.string.timeout)
    }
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
        instance = AutoCompleteTextView(this).apply {
            setText(saved?.getString("instance") ?: "full")
            setHint(R.string.instance)
            isSingleLine = true
            threshold = 1
            setOnClickListener { if (adapter != null) showDropDown() }
        }
        column.addView(instance)
        fun button(id: Int, click: () -> Unit) {
            column.addView(Button(this).apply { setText(id); setOnClickListener { click() } })
        }
        button(R.string.connect) { requestPermissions(arrayOf(permission), 1) }
        for ((label, command) in listOf(
            R.string.list to Command.LIST, R.string.info to Command.INFO,
            R.string.login to Command.LOGIN, R.string.sessions to Command.SESSIONS,
            R.string.doctor to Command.DOCTOR, R.string.desktop to Command.OPENBOX,
            R.string.stop to Command.STOP, R.string.profiles to Command.PROFILES,
            R.string.logs to Command.LOGS, R.string.integration to Command.BRIDGE,
            R.string.policy to Command.UPDATE_POLICY
        )) button(label) { runMilk(command) }
        button(R.string.docs) {
            val page = Uri.parse("https://github.com/Snowyy777/MilkLinux#readme")
            runCatching { startActivity(Intent(Intent.ACTION_VIEW, page)) }
                .onFailure { message.text = page.toString() }
        }
    }

    override fun onSaveInstanceState(state: Bundle) {
        state.putString("instance", instance.text.toString().take(32))
        super.onSaveInstanceState(state)
    }

    private fun clearCallback() {
        message.removeCallbacks(timeout)
        if (requestId == CommandResult.active?.first) CommandResult.active = null
        callback?.cancel()
        callback = null
        requestId = null
    }

    override fun onDestroy() {
        clearCallback()
        super.onDestroy()
    }

    private fun resultIntent(command: Command): PendingIntent {
        val id = UUID.randomUUID().toString()
        requestId = id
        CommandResult.active = id to { bundle: Bundle? ->
            clearCallback()
            val result = runCatching {
                requireNotNull(bundle)
                require(bundle.getInt("err", 0) == RESULT_OK)
                val code = bundle.getInt("exitCode", -1)
                require(code == 0 || (code == 1 && command == Command.DOCTOR))
                resultText(bundle.getString("stdout", ""))
            }.getOrNull()
            if (result == null) message.setText(R.string.failed)
            else if (result.isEmpty()) message.setText(R.string.empty)
            else {
                message.text = result
                if (command == Command.LIST) {
                    val names = instanceNames(result)
                    instance.setAdapter(ArrayAdapter(this, android.R.layout.simple_dropdown_item_1line, names))
                    instance.requestFocus()
                    if (names.isNotEmpty()) instance.showDropDown()
                }
            }
        }
        // Termux must fill the result bundle. The target and action are fixed.
        val flags = PendingIntent.FLAG_ONE_SHOT or
            (if (Build.VERSION.SDK_INT >= 31) PendingIntent.FLAG_MUTABLE else 0)
        val target = Intent(this, CommandResult::class.java).setAction(id)
        return PendingIntent.getBroadcast(this, 0, target, flags).also {
            callback = it
            message.postDelayed(timeout, 30000)
        }
    }

    private fun runMilk(command: Command) {
        val argv = runCatching { command.arguments(instance.text.toString()) }.getOrNull()
        if (argv == null) {
            message.setText(R.string.instance)
            return
        }
        if (checkSelfPermission(permission) != PackageManager.PERMISSION_GRANTED) {
            message.setText(R.string.notice)
            return
        }
        clearCallback()
        try {
            val files = packageManager.getApplicationInfo("com.termux", 0).dataDir + "/files"
            val work = "$files/home/MilkLinux"
            val request = Intent("com.termux.RUN_COMMAND").apply {
                setClassName("com.termux", "com.termux.app.RunCommandService")
                putExtra("com.termux.RUN_COMMAND_PATH", "$files/usr/bin/python")
                putExtra("com.termux.RUN_COMMAND_WORKDIR", work)
                putExtra("com.termux.RUN_COMMAND_ARGUMENTS", (listOf("$work/milk") + argv).toTypedArray())
                putExtra("com.termux.RUN_COMMAND_BACKGROUND", command.inlineResult)
                if (command.inlineResult) {
                    putExtra("com.termux.RUN_COMMAND_PENDING_INTENT", resultIntent(command))
                } else putExtra("com.termux.RUN_COMMAND_SESSION_ACTION", "0")
            }
            checkNotNull(startService(request))
            message.setText(if (command.inlineResult) R.string.waiting else R.string.sent)
        } catch (_: Exception) {
            clearCallback()
            message.setText(R.string.failed)
        }
    }
}
