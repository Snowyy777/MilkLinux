package org.milklinux.manager

import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Bundle

/** An explicit, one-shot PendingIntent supplies the result to this private receiver. */
class CommandResult : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        val request = active ?: return
        if (request.first != intent.action) return
        active = null
        request.second(runCatching { intent.getBundleExtra("result") }.getOrNull())
    }

    companion object {
        internal var active: Pair<String, (Bundle?) -> Unit>? = null
    }
}
