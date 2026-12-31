package com.shakessalmon.nasinlukapona

import android.app.Activity
import android.content.Intent
import android.os.Bundle
import android.provider.Settings
import android.text.InputType
import android.view.Gravity
import android.view.inputmethod.InputMethodManager
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

/** The app itself: how to turn the keyboard on, and a place to try it. */
class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val pad = (16 * resources.displayMetrics.density).toInt()
        val column = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(pad, pad, pad, pad)
        }
        fun line(s: String, sp: Float = 15f) = column.addView(TextView(this).apply {
            text = s
            textSize = sp
            setPadding(0, pad / 2, 0, pad / 4)
        })
        fun button(label: String, onClick: () -> Unit) = column.addView(Button(this).apply {
            text = label
            setOnClickListener { onClick() }
        })

        line("Turn on the keyboard", 18f)
        line("1. Turn on ilo Puliku in the keyboard settings. The app has no internet access, so nothing you type leaves the phone.")
        button("Open keyboard settings") { startActivity(Intent(Settings.ACTION_INPUT_METHOD_SETTINGS)) }
        line("2. Choose ilo Puliku as your keyboard.")
        button("Choose keyboard") { getSystemService(InputMethodManager::class.java)?.showInputMethodPicker() }

        line("Try it", 18f)
        column.addView(EditText(this).apply {
            minLines = 3
            gravity = Gravity.TOP
            hint = "toki!"
            typeface = KeyboardData(this@MainActivity).glyphFont   // Latin letters fall back to the system font
            inputType = InputType.TYPE_CLASS_TEXT or InputType.TYPE_TEXT_FLAG_MULTI_LINE or InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS
        })

        line("How to type", 18f)
        listOf(
            "Tap a key for the word in the middle, or flick left, up, right or down for the words around it. A space is added after each word.",
            "Most words sit in the direction their glyph points: mi ↓, sina ↑, ona ←, ike ↓, lili ← / suli →.",
            "Left column: ABC letters · layer 2 · layer 3 · globe. Flick ABC to type sitelen pona characters (UCSUR) instead of Latin letters; flick it back the same way. Tap the globe for the next keyboard; flick it to switch the keys between glyphs and Latin letters.",
            "Tap layer 2 or 3 to type one word from it; flick the key instead to keep the layer open.",
            "In ABC, a letter at the start of a word is capitalized for you, since names are. Tap a/A to switch the case of the last letter. Flick the top left key there for the other layout, ABC DEF as on Japanese phones.",
            "Right column: delete (hold to repeat) · space (← : and ↓ delete a word) · punctuation (tap . ← , ↑ ? ↓ !) · return.",
            "In sitelen pona: space (← [ and ↑ ] start and end a cartouche, for names) · punctuation (tap: middle dot, ← 「, ↑ 」, ↓ colon) · the bottom row of layer 3 has ( ) and { } for long glyphs, ? and !. Other apps need a sitelen pona font to show these characters.",
            "Version ${packageManager.getPackageInfo(packageName, 0).versionName}",
        ).forEach { line(it) }

        setContentView(ScrollView(this).apply { addView(column) })
    }
}
