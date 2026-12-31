package com.shakessalmon.nasinlukapona

/** The sitelen pona control characters and punctuation (UCSUR), and the rules that need no Android classes. */
object TypingRules {
    private fun cp(c: Int) = String(Character.toChars(c))

    val CARTOUCHE_START = cp(0xF1990)
    val CARTOUCHE_END = cp(0xF1991)
    val DOT = cp(0xF199C)
    val COLON = cp(0xF199D)
    const val WIDE_SPACE = "\u3000"

    /** What the bottom row of layer 3 types in sitelen pona; the glyph between ( ) or { } is drawn long. */
    val CONTROLS = mapOf(
        "(" to cp(0xF1997), ")" to cp(0xF1998), "{" to cp(0xF199A), "}" to cp(0xF199B),
        "[" to CARTOUCHE_START, "]" to CARTOUCHE_END,
    )

    fun isGlyph(codePoint: Int) = codePoint in 0xF1900..0xF19FF

    private fun standsAlone(codePoint: Int) = isGlyph(codePoint) || codePoint == 0x3000 || codePoint == 0x300C || codePoint == 0x300D

    /**
     * How many UTF-16 units "delete a word" removes from the end of [before]: one sitelen pona character or wide space,
     * or a Latin word with the punctuation and spaces after it. 0 if there is nothing to delete.
     */
    fun wordLength(before: String): Int {
        if (before.isEmpty()) return 0
        val last = before.codePointBefore(before.length)
        if (standsAlone(last)) return Character.charCount(last)
        var i = before.length
        while (i > 0 && before[i - 1].isWhitespace() && before[i - 1] != '\u3000') i--
        while (i > 0) {
            val c = before.codePointBefore(i)
            if (Character.isWhitespace(c) || standsAlone(c)) break
            i -= Character.charCount(c)
        }
        return before.length - i
    }

    /** ABC: a letter that starts a word is capitalized, since names in toki pona always are (jan Sonja). */
    fun letter(before: String, s: String): String {
        val startsWord = before.isEmpty() || before.last().isWhitespace()
        return if (startsWord && s.length == 1 && s[0].isLowerCase()) s.uppercase() else s
    }

    /** A Latin word with a space after it, and one before it if the text does not end in one. */
    fun word(before: String, word: String) = (if (before.isNotEmpty() && !before.last().isWhitespace()) " " else "") + word + " "
}
