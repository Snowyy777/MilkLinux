package org.milklinux.manager

internal enum class Command(val inlineResult: Boolean, private vararg val args: String) {
    LIST(true, "list"), INFO(true, "info"), SESSIONS(true, "sessions"),
    PROFILES(true, "profile", "list"), BRIDGE(true, "android", "status"),
    DOCTOR(true, "doctor", "--quick"), UPDATE_POLICY(true, "auto-update", "status"),
    LOGIN(false, "login"), OPENBOX(false, "desktop", "openbox"),
    STOP(false, "desktop", "stop"), LOGS(false, "logs");

    fun arguments(name: String): List<String> {
        if (this == LIST) return args.toList()
        require(name.matches(instancePattern))
        return listOf(args.first(), "--name", name) + args.drop(1)
    }
}

internal val instancePattern = Regex("[a-z0-9][a-z0-9_-]{0,31}")

// Never forward returned text to another command. Only names from 'milk list'
// can populate the selector, and they are revalidated at dispatch.
internal fun instanceNames(text: String): List<String> =
    text.take(8192).lineSequence().mapNotNull {
        Regex("""^[* ] ([a-z0-9][a-z0-9_-]{0,31}) +(?:yes|no) *$""").matchEntire(it)?.groupValues?.get(1)
    }.distinct().take(64).toList()

internal fun resultText(output: String): String = output.take(8192).filter {
    it == '\n' || (it >= ' ' && !it.isISOControl() && Character.getType(it) != Character.FORMAT.toInt())
}.trim()
