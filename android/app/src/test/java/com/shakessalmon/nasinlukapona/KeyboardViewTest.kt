package com.shakessalmon.nasinlukapona

import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.RectF
import android.inputmethodservice.InputMethodService
import android.view.KeyEvent
import android.view.MotionEvent
import android.view.View
import android.view.inputmethod.BaseInputConnection
import android.widget.EditText
import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Before
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.Robolectric
import org.robolectric.RobolectricTestRunner
import org.robolectric.RuntimeEnvironment
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode

/** Taps and flicks the real keyboard view, checks the text it types, and saves pictures to app/build/shots. */
@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34], qualifiers = "w390dp-h844dp-xhdpi")
@GraphicsMode(GraphicsMode.Mode.NATIVE)
class KeyboardViewTest {
    // key numbers, in rows of five
    private val abc = 0
    private val delete = 4
    private val layer2 = 5
    private val space = 9
    private val layer3 = 10
    private val punctuation = 14

    // slots
    private val left = 1
    private val up = 2
    private val right = 3
    private val down = 4

    private lateinit var ime: NasinIME
    private lateinit var edit: EditText
    private lateinit var view: KeyboardView
    private val keysField = KeyboardView::class.java.getDeclaredField("keys").apply { isAccessible = true }

    @Before fun setUp() {
        ime = Robolectric.buildService(NasinIME::class.java).create().get()
        edit = EditText(RuntimeEnvironment.getApplication())
        val connection = object : BaseInputConnection(edit, true) {
            override fun getEditable() = edit.text
            override fun sendKeyEvent(e: KeyEvent): Boolean =
                e.action != KeyEvent.ACTION_DOWN || edit.keyListener.onKeyDown(edit, edit.text, e.keyCode, e)
        }
        InputMethodService::class.java.getDeclaredField("mStartedInputConnection").apply { isAccessible = true }.set(ime, connection)
        view = KeyboardView(ime, ime)
        val width = (390 * view.resources.displayMetrics.density).toInt()
        view.measure(View.MeasureSpec.makeMeasureSpec(width, View.MeasureSpec.EXACTLY), 0)
        view.layout(0, 0, width, view.measuredHeight)
    }

    private fun press(key: Int, slot: Int = 0, picture: String? = null) {
        val k = (keysField.get(view) as List<*>)[key]!!
        val r = k.javaClass.getDeclaredField("rect").apply { isAccessible = true }.get(k) as RectF
        val d = 30 * view.resources.displayMetrics.density
        val x = r.centerX() + d * (if (slot == left) -1 else if (slot == right) 1 else 0)
        val y = r.centerY() + d * (if (slot == up) -1 else if (slot == down) 1 else 0)
        fun touch(action: Int, x: Float, y: Float) = view.dispatchTouchEvent(MotionEvent.obtain(0, 0, action, x, y, 0))
        touch(MotionEvent.ACTION_DOWN, r.centerX(), r.centerY())
        touch(MotionEvent.ACTION_MOVE, x, y)
        picture?.let(::picture)
        touch(MotionEvent.ACTION_UP, x, y)
    }

    private fun picture(name: String) {
        val b = Bitmap.createBitmap(view.width, view.height, Bitmap.Config.ARGB_8888)
        view.draw(Canvas(b))
        File("build/shots").mkdirs()
        File("build/shots/$name.png").outputStream().use { b.compress(Bitmap.CompressFormat.PNG, 100, it) }
    }

    private fun typed() = edit.text.toString().also { edit.text.clear() }
    private fun glyph(word: String) = ime.data.glyphs.getValue(word)

    @Test fun latin() {
        picture("latin1")
        press(1, down, "guide"); press(7); press(punctuation)
        assertEquals("mi toki. ", typed())
        press(1, down); press(1); press(space, left)
        assertEquals("mi ni: ", typed())
        press(1, down); press(7); press(space, down, "space-down")
        assertEquals("mi ", edit.text.toString())
        press(delete, left)
        assertEquals("mi", typed())
    }

    @Test fun letters() {
        press(abc); picture("abc1")
        press(1); press(3)
        assertEquals("So", typed())
        press(abc, up); picture("abc2")
        press(2); press(3); press(18, left)
        assertEquals("Ad, ", typed())
    }

    @Test fun sitelenPona() {
        press(abc, up, "switch"); picture("sp1")
        press(1, down); press(7)
        assertEquals(glyph("mi") + glyph("toki"), edit.text.toString())
        press(delete)
        assertEquals(glyph("mi"), edit.text.toString())
        press(space); press(space, down)
        assertEquals(glyph("mi"), typed())
        press(space, left); press(space, up); press(punctuation); press(punctuation, left); press(punctuation, up); press(punctuation, down)
        assertEquals(TypingRules.CARTOUCHE_START + TypingRules.CARTOUCHE_END + TypingRules.DOT + "「」" + TypingRules.COLON, typed())
        press(layer3, up); picture("sp3")
        press(16); press(17, right); press(17, up)
        assertEquals(TypingRules.CONTROLS["("] + TypingRules.CONTROLS["}"] + "!", typed())
    }

    @Test fun layerForOneWord() {
        press(layer2); picture("layer2")
        press(1); press(7)
        assertEquals(ime.data.layers[1][0][0] + " toki ", typed())
        press(layer2, up); press(1); press(1)
        assertEquals((ime.data.layers[1][0][0] + " ").repeat(2), typed())
    }
}
