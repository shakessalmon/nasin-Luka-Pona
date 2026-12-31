# Draw the how-to pictures docs/guide-en.png (English) and docs/guide-sp.png (sitelen pona) from data/layout.json.
# usage: python3 scripts/make_guide.py
# Needs Node.js with Playwright (Chromium) to turn the drawing into a PNG. The Latin text is set in Inter.
# The keyboard is drawn as in the Keyman version: typing Latin letters for English, sitelen pona for sitelen pona.
import ast, html, json, os, pathlib, subprocess, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
LAYOUT = json.load(open(ROOT / "data/layout.json"))
UCSUR = {w["word"]: chr(int(w["ucsur"][2:], 16)) for w in json.load(open(ROOT / "data/words.json"))}
# the two ABC layouts, and the symbols on page 3 in sitelen pona, as written in make_keyman.py
ABC, ABCJ, CTRL_ROW = (ast.literal_eval(n.value) for v in ("ABC", "ABCJ", "CTRL_ROW") for n in ast.parse((ROOT / "scripts/make_keyman.py").read_text()).body
             if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == v)
FONT = ROOT / "fonts/nasin-nanpa-4.0.2-UCSUR.otf"
MARK = {"[": "\U000F1990", "]": "\U000F1991", "·": "\U000F199C", ":": "\U000F199D", "(": "\U000F1997", ")": "\U000F1998", "_": "\u3000"}
TICK = .2                      # top of those lines below the baseline, in em
ARROWS = "⇦⇧⇨⇩"
W, H = 1200, 1994
INK, MUTED, BG, ACC, SOFT = "#1d2226", "#59636c", "#eef0f2", "#1f6f5c", "#d5e8e1"      # colors of the web version
BOARD, KEY, SIDE = "#333333", "#777777", "#555555"                                    # and of the Keyman keyboard

def sp(s):
    """toki pona words -> sitelen pona; [ ] cartouche, · middle dot, ( ) long glyph, _ wide space"""
    return "".join(t if t in ARROWS else MARK.get(t) or UCSUR.get(t, t) for t in s.split())

out = []
def rect(x, y, w, h, fill, r=9, stroke="none", sw=0):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def text(x, y, s, size, fill=INK, anchor="start", weight=400, glyphs=False, opacity=1):
    fam = "SP, Inter, sans-serif" if glyphs else "Inter, sans-serif"
    s = html.escape(s).replace("  ", "\u2003")
    for a in ARROWS:                                          # flick arrows: hollow, so that they do not look like ni
        s = s.replace(a, f'<tspan font-family="DejaVu Sans" font-weight="700" fill="{ACC}">{a}</tspan>')
    out.append(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
               f'text-anchor="{anchor}" opacity="{opacity}">{s}</text>')
def centered(cx, cy, s, size, fill, glyphs=True, opacity=1, weight=400):
    text(cx, cy + size * (0.38 if glyphs else 0.36), s, size, fill, "middle", weight, glyphs, opacity)
def line(pts, color=ACC, sw=2.5, arrow=False, dot=False):
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    out.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"'
               + (' marker-end="url(#head)"' if arrow else "") + "/>")
    if dot: out.append(f'<circle cx="{pts[-1][0]}" cy="{pts[-1][1]}" r="5" fill="{color}"/>')
def icon(name, cx, cy, s=1, color="#fff", sw=3):
    d = {"bksp": '<path d="M-20 0 L-9 -13 H20 V13 H-9 Z"/><path d="M0 -6 L11 6 M11 -6 L0 6"/>',
         "globe": '<circle r="17"/><ellipse rx="7.5" ry="17"/><path d="M-17 0 H17 M-14.5 -8.5 H14.5 M-14.5 8.5 H14.5"/>',
         "enter": '<path d="M16 -12 V3 H-14 M-5 -7 L-15 3 L-5 13"/>',
         "space": '<path d="M-13 -5 V5 H13 V-5"/>'}[name]
    out.append(f'<g transform="translate({cx} {cy}) scale({s})" fill="none" stroke="{color}" stroke-width="{sw}" '
               f'stroke-linecap="round" stroke-linejoin="round">{d}</g>')

def name_ticks(x, y, size, n):
    """n small lines under each of the three glyphs in the cartouche of "ilo [ pu li ku ]", as newer versions of
    nasin nanpa draw them"""
    from fontTools.ttLib import TTFont
    f = TTFont(FONT); adv = lambda ch: f["hmtx"][f.getBestCmap()[ord(ch)]][0] / f["head"].unitsPerEm * size
    x += adv(UCSUR["ilo"]) + adv(MARK["["])
    for w in ("pu", "li", "ku"):
        mid = x + adv(UCSUR[w]) / 2
        for k in range(n):
            tx = mid + (k - (n - 1) / 2) * size * .2
            line([(tx, y + TICK * size), (tx, y + (TICK + .08) * size)], INK, size * .1)
        x += adv(UCSUR[w])

# ---- keyboard geometry
KX, KY, SW, MW, KH, G = 296, 452, 88, 132, 92, 10
colx = [KX] + [KX + SW + G + i * (MW + G) for i in range(3)] + [KX + SW + G + 3 * (MW + G)]
KW, KBH = colx[4] + SW - KX, 4 * KH + 3 * G
rowy = [KY + r * (KH + G) for r in range(4)]
OFF = {1: (-1, 0), 2: (0, -1), 3: (1, 0), 4: (0, 1)}       # flick slots: left, up, right, down

def draw(lang):
    out.clear()
    en = lang == "en"
    T = lambda e, t: e if en else sp(t)
    glyphs = not en
    say = lambda x, y, e, t, size, **k: text(x, y, T(e, t), size if en else round(size * 1.3), glyphs=glyphs, **k)
    rect(0, 0, W, H, BG, 0)

    # title
    if en:
        text(40, 88, "ilo Puliku", 54, weight=700)
        text(320, 86, "A flick keyboard for toki pona. One tap or flick types one word.", 25, MUTED)
    else:
        # the name in nasin sitelen kalama pi linja lili: the lines under a glyph count the letters to read (pu li ku)
        text(40, 88, sp("ilo [ pu li ku ]"), 60, glyphs=True)
        name_ticks(40, 88, 60, 2)
        text(400, 86, sp("nena wan la _ nimi wan li kama"), 38, MUTED, glyphs=True)

    # one key, large, with its flicks
    word = LAYOUT[0][0]["w"]
    kx = colx[1] + MW / 2
    cx, cy, S, D = kx, 262, 74, 97
    rect(cx - 150, cy - 144, 300, 288, "#ffffff", 18, ACC, 2.5)
    line([(kx, rowy[0] - 14), (kx, cy + 146)])
    for i, w in enumerate(word):
        dx, dy = OFF.get(i, (0, 0)); x, y = cx + dx * D, cy + dy * D
        hot = i == 4
        rect(x - S / 2, y - S / 2, S, S, ACC if hot else KEY, 10)
        centered(x, y - (10 if en else 0), UCSUR[w], 44 if en else 56, "#fff")
        if i: text(cx + dx * D / 2, cy + dy * D / 2 + 7, " ⇦⇧⇨⇩"[i], 20, anchor="middle")
        if en: text(x, y + S / 2 - 8, w, 17, "#fff", "middle", 600)

    tx = 660
    say(tx, 186, "Tap a key for the word in the middle.", "o luka e nena la _ nimi insa li kama", 25, weight=600)
    if en: text(tx, 220, "Tap this key: ni", 22, MUTED)
    else:
        text(tx, 236, sp("ni _ o luka"), 34, MUTED, glyphs=True)
    say(tx, 288 if en else 300, "Flick for a word around it.", "o tawa e luka la _ nimi poka li kama", 25, weight=600)
    if en:
        text(tx, 324, "⇩ mi    ⇦ ona    ⇧ sina    ⇨ jan", 23)
        text(tx, 366, "If a glyph points somewhere, flick that way.", 22, MUTED)
    else:
        for i, x in ((4, 0), (1, 118), (2, 236), (3, 354)):
            text(tx + x, 358, " ⇦⇧⇨⇩"[i] + UCSUR[word[i]], 40, glyphs=True)

    # keyboard
    rect(KX - 14, KY - 14, KW + 28, KBH + 28, BOARD, 18)
    def key(x, y, w, fill, slots=(), main=None, size=36):
        rect(x, y, w, KH, fill, 7)
        mx, my = x + w / 2, y + KH / 2
        if main: main(mx, my)
        for i, s in enumerate(slots):
            if not s: continue
            dx, dy = OFF.get(i, (0, 0))
            latin = len(s) > 1 and s.isascii() or s in "[],.?!:"
            centered(mx + dx * (w / 2 - 17), my + dy * (KH / 2 - 14), s, (size if not i else 21), "#fff", not latin, 1 if not i else .72)
    other = sp("sitelen pona") if en else "lasina"
    key(colx[0], rowy[0], SW, KEY, ["ABC", "", other], size=27)
    key(colx[0], rowy[1], SW, KEY, [UCSUR["soweli"]], size=44)
    key(colx[0], rowy[2], SW, KEY, [UCSUR["poki"]], size=44)
    key(colx[0], rowy[3], SW, SIDE, main=lambda x, y: icon("globe", x, y))
    for n, k in enumerate(LAYOUT[0]):
        key(colx[1 + n % 3], rowy[n // 3], MW, KEY, [UCSUR.get(w, "") for w in k["w"]])
    key(colx[4], rowy[0], SW, SIDE, main=lambda x, y: icon("bksp", x, y))
    sp_marks = [":", "", ""] if en else ["[", "]", ""]
    def space(x, y):
        icon("space", x, y); icon("bksp", x, y + KH / 2 - 14, .42, "#c9c9c9", 4)
    key(colx[4], rowy[1], SW, SIDE, ["", *sp_marks], space)
    key(colx[4], rowy[2], SW, SIDE, [".", ",", "?", "", "!"] if en else [MARK["·"], "「", "」", "", MARK[":"]], size=36)
    key(colx[4], rowy[3], SW, SIDE, main=lambda x, y: icon("enter", x, y))
    rect(colx[1] - 2, rowy[0] - 2, MW + 4, KH + 4, "none", 9, "#7fe0c3", 4)

    # what the side keys do
    RX, edge = KX + KW + 52, KX - 14
    def note(side, r, head, *lines):
        y = rowy[r] + KH / 2
        x, end = (edge - 38, "end") if side == "l" else (RX, "start")
        n = len(lines)
        step, hs, ls = ((24, 23, 19) if len(lines) < 3 else (22, 22, 18)) if en else (27 if len(lines) > 1 else 34, 29, 24)
        y0 = y - (n * step) / 2 + hs * .36
        text(x, y0, head if en else sp(head), hs, weight=700, glyphs=glyphs, anchor=end)
        for i, l in enumerate(lines): text(x, y0 + (i + 1) * step + 2, l if en else sp(l), ls, MUTED, glyphs=glyphs, anchor=end)
        if side == "l": line([(edge - 26, y), (colx[0], y)], dot=True)
        else: line([(RX - 12, y), (colx[4] + SW, y)], dot=True)
    if en:
        note("l", 0, "Letters", "Flick ⇧ to type", "sitelen pona (UCSUR)")
        note("l", 1, "Page 2", "Tap: one word, then", "back to page 1", "Flick ⇧: stay there")
        note("l", 2, "Page 3", "Tap: one word, then", "back to page 1", "Flick ⇧: stay there")
        note("l", 3, "Next keyboard")
        note("r", 0, "Delete a letter")
        note("r", 1, "Space", "Flick ⇩ to", "delete a word")
        note("r", 2, "Punctuation", "⇦ comma", "⇧ ?    ⇩ !")
        note("r", 3, "New line")
    else:
        note("l", 0, "nimi jan", "⇧ sitelen lasina")
        note("l", 1, "lipu nanpa tu", "o luka _ nimi wan", "⇧ awen")
        note("l", 2, "lipu nanpa tu wan", "o luka _ nimi wan", "⇧ awen")
        note("l", 3, "ilo nena ante")
        note("r", 0, "sitelen wan li weka")
        note("r", 1, "lupa", "⇦ [ nimi jan ] ⇧", "⇩ nimi wan li weka")
        note("r", 2, "sitelen lili")
        note("r", 3, "toki li tawa anpa")

    # a sentence, step by step
    y = KY + KBH + 52
    rect(40, y, W - 80, 214, "#ffffff", 18)
    say(68, y + 46, "Try it", "o alasa kepeken", 25, weight=700)
    steps = [("mi", 0, 4), ("toki", 4, 0), ("pona", 7, 0)]
    x = 68
    for w, n, slot in steps:
        rect(x, y + 72, 140, 112, KEY, 9)
        mx, my = x + 70, y + 128
        for i, s in enumerate(LAYOUT[0][n]["w"]):
            if not s: continue
            dx, dy = OFF.get(i, (0, 0)); hot = i == slot
            px, py = mx + dx * 51, my + dy * 39
            if hot:
                out.append(f'<circle cx="{px}" cy="{py}" r="{16 if i else 26}" fill="{ACC}"/>')
            centered(px, py, UCSUR[s], 23 if i else 40, "#fff", True, 1 if hot or not i else .6)
        x += 140
        if en:
            text(x + 14, y + 122, "Flick ⇩" if slot else "Tap", 20, MUTED); text(x + 14, y + 152, w, 26, weight=700)
        else:
            if slot: text(x + 14, y + 114, "⇩", 36)
            else: text(x + 14, y + 114, UCSUR["luka"], 32, MUTED, glyphs=True)
            text(x + 12, y + 170, UCSUR[w], 44, glyphs=True)
        x += (108 if slot else 92) if en else 90
    ax = x + 26 if en else x + 40
    line([(ax, y + 128), (ax + 44, y + 128)], ACC, 4, arrow=True)
    if en: text(ax + 66, y + 139, "mi toki pona", 32, weight=700)
    else: text(ax + 84, y + 152, sp("mi toki pona"), 64, glyphs=True)
    # how the words are divided
    y += 214 + 50
    say(40, y + 8, "Where the words are", "nimi li lon lipu seme", 29, weight=700)
    say(40, y + 46, "The most common words are on page 1, and related words share a key.",
        "nimi pi kulupu sama li lon nena sama", 22, fill=MUTED)
    say(40, y + 78 if en else y + 90, "Pages 2 and 3 are for one word: after it, the keyboard goes back to page 1 by itself.",
        "lipu nanpa tu anu tu wan la _ sina pana e nimi wan la _ lipu nanpa wan li kama sin", 22, fill=MUTED)
    y += 108
    NW = [sum(bool(w) for k in page for w in k["w"]) for page in LAYOUT]
    cards = [("Page 1", "lipu nanpa wan", f"{NW[0]} words: about 87% of", "real toki pona text", "nimi pi kepeken mute"),
             ("Page 2", "lipu nanpa tu", f"{NW[1]} words: nature, body,", "people, feelings, colors", "ma _ sijelo _ jan"),
             ("Page 3", "lipu nanpa tu wan", f"{NW[2]} words: position, boxes,", "objects, shapes", "lon _ poki _ ijo")]
    for n, (e, t, e1, e2, t1) in enumerate(cards):
        x = 40 + n * 380
        rect(x, y, 360, 336, "#ffffff", 18)
        icon_ = ["toki", "soweli", "poki"][n]
        rect(x + 22, y + 20, 56, 56, KEY, 7); centered(x + 50, y + 48, UCSUR[icon_], 34, "#fff")
        if en:
            text(x + 94, y + 38, e, 23, weight=700); text(x + 94, y + 62, e1, 18, MUTED); text(x + 94, y + 84, e2, 18, MUTED)
        else:
            text(x + 94, y + 46, sp(t), 30, weight=700, glyphs=True); text(x + 94, y + 84, sp(t1), 27, MUTED, glyphs=True)
        for i, k in enumerate(LAYOUT[n]):
            if n == 2 and i > 8 and not en: k = {"w": CTRL_ROW[i - 9]}
            bx, by = x + 22 + i % 3 * 107, y + 104 + i // 3 * 54
            rect(bx, by, 101, 48, KEY if any(k["w"]) else "#e4e7ea", 6)
            for j, w in enumerate(k["w"]):
                if not w: continue
                dx, dy = OFF.get(j, (0, 0))
                centered(bx + 50.5 + dx * 36, by + 24 + dy * 15.5, UCSUR.get(w, w), 13 if j else 21, "#fff", w in UCSUR, .8 if j else 1)

    # the ABC page and its two layouts
    y += 336 + 24
    rect(40, y, W - 80, 306, "#ffffff", 18)
    if en:
        text(68, y + 50, "The ABC page", 25, weight=700)
        for i, l in enumerate(("For names and other words.", "It has two layouts: flick the", "top left key ⇧ to switch.", "The keyboard remembers", "your choice.", "", "Tap that key to go back", "to page 1.")):
            text(68, y + 86 + i * 25, l, 19, MUTED)
    else:
        text(68, y + 56, sp("lipu ABC"), 32, weight=700, glyphs=True)
        for i, l in enumerate(("nimi jan li lon ni", "⇧ nasin li ante", "o luka _ lipu nanpa wan")):
            text(68, y + 108 + i * 46, sp(l), 28, MUTED, glyphs=True)
    def letters(x, y, keys, other, cap):
        rect(x - 10, y - 10, 354, 232, BOARD, 12)
        rect(x, y, 58, 48, KEY, 6); rect(x - 1.5, y - 1.5, 61, 51, "none", 7, "#7fe0c3", 3)
        centered(x + 29, y + 11, other, 13, "#fff", False); centered(x + 29, y + 31, UCSUR["toki"], 25, "#fff")
        for i, k in enumerate(keys):
            bx, by = x + 64 + i % 3 * 91, y + i // 3 * 54.6
            rect(bx, by, 85, 48, KEY, 6)
            for j, c in enumerate(k):
                if not c: continue
                dx, dy = OFF.get(j, (0, 0))
                centered(bx + 42.5 + dx * 32, by + 24 + dy * 16, "a/A" if c == "case" else c, 13 if j else 20, "#fff", False, .8 if j else 1)
        if cap: text(x + 167, y + 250, cap, 18, MUTED, "middle")
    letters(374, y + 28, ABC, "ABC", "sronhatie: common letters are taps" if en else "")
    letters(800, y + 28, ABCJ, "SRO", "ABC DEF: as on Japanese phones" if en else "")
    text(757, y + 118, "⇧", 34, anchor="middle")
    line([(738, y + 146), (776, y + 146)], ACC, 4, arrow=True); line([(776, y + 166), (738, y + 166)], ACC, 4, arrow=True)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs><marker id="head" '
            f'viewBox="0 0 10 10" refX="6" refY="5" markerWidth="3.6" markerHeight="3.6" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="{ACC}"/></marker></defs>'
            + "".join(out) + "</svg>")

RENDER = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:%d,height:%d},deviceScaleFactor:2});
for(const [h,o] of JSON.parse(process.argv[2])){await p.goto('file://'+h);await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:o});}
await b.close();})();""" % (W, H)
with tempfile.TemporaryDirectory() as d:
    jobs = []
    for lang in ("en", "sp"):
        page = pathlib.Path(d, lang + ".html")
        page.write_text(f'<!doctype html><meta charset="utf-8"><style>@font-face{{font-family:SP;src:url("{FONT.as_uri()}")}}'
                        f'body{{margin:0}}svg{{display:block}}</style>{draw(lang)}')
        jobs.append([str(page), str(ROOT / f"docs/guide-{lang}.png")])
    js = pathlib.Path(d, "render.js"); js.write_text(RENDER)
    subprocess.run(["node", str(js), json.dumps(jobs)], check=True)
    print("wrote", *(os.path.relpath(o, ROOT) for _, o in jobs))
