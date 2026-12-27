package org.milklinux.manager

import org.junit.Assert.*
import org.junit.Test

class CommandsTest {
    @Test fun boundedNames() {
        val rows = "  NAME  PACMAN\n* full  yes\n  demo-1  no\n  /tmp  no\n  x;id  yes\n  full  yes\n"
        assertEquals(listOf("full", "demo-1"), instanceNames(rows))
        assertEquals(64, instanceNames((1..90).joinToString("\n") { "  lab$it yes" }).size)
        assertEquals("a\nb", resultText("a\u0000\n\u202eb"))
        assertEquals(8192, resultText("x".repeat(9000)).length)
    }

    @Test fun fixedActions() {
        assertEquals(listOf("list"), Command.LIST.arguments(""))
        for (action in Command.entries.filter { it != Command.LIST }) {
            for (bad in listOf("--name", "../full", "lab;id", "", "A", "x".repeat(33))) {
                assertThrows(IllegalArgumentException::class.java) { action.arguments(bad) }
            }
            assertEquals(listOf("--name", "lab"), action.arguments("lab").subList(1, 3))
        }
        assertEquals(setOf(Command.LOGIN, Command.LOGS, Command.OPENBOX, Command.STOP),
            Command.entries.filterNot { it.inlineResult }.toSet())
    }
}
