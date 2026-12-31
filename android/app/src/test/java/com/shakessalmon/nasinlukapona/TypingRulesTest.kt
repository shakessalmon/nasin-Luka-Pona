package com.shakessalmon.nasinlukapona

import org.junit.Assert.assertEquals
import org.junit.Test

class TypingRulesTest {
    private val toki = String(Character.toChars(0xF196C))
    private fun afterDelete(s: String) = s.dropLast(TypingRules.wordLength(s))

    @Test fun deletesLatinWords() {
        assertEquals("mi toki ", afterDelete("mi toki pona "))
        assertEquals("mi ", afterDelete("mi toki: "))
        assertEquals("", afterDelete("mi"))
        assertEquals("", afterDelete(""))
    }

    @Test fun deletesOneSitelenPonaCharacter() {
        assertEquals(toki, afterDelete(toki + toki))
        assertEquals(toki, afterDelete(toki + TypingRules.WIDE_SPACE))
        assertEquals(toki, afterDelete(toki + TypingRules.CARTOUCHE_START))
        assertEquals(toki, afterDelete(toki + "「"))
        assertEquals(toki, afterDelete(toki + "Sonja "))
    }

    @Test fun startsNamesWithACapital() {
        assertEquals("S", TypingRules.letter("jan ", "s"))
        assertEquals("o", TypingRules.letter("jan S", "o"))
        assertEquals("S", TypingRules.letter("", "s"))
        assertEquals("@", TypingRules.letter("", "@"))
    }

    @Test fun spacesWords() {
        assertEquals("toki ", TypingRules.word("mi ", "toki"))
        assertEquals(" toki ", TypingRules.word("mi", "toki"))
        assertEquals("toki ", TypingRules.word("", "toki"))
    }
}
