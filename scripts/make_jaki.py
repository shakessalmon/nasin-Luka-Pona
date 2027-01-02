# Makes web/jaki.html, the experimental "ilo Puliku jaki": nine slots per key (diagonal flicks), two word pages,
# nimisin and digits. Everything else comes from web/index.html, so run this again after changing that page.
# usage: python3 scripts/make_jaki.py   (needs fonttools and brotli)
import base64, io, json, os, re
from fontTools import subset
from fontTools.ttLib import TTFont

root = os.path.join(os.path.dirname(__file__), "..")
words = json.load(open(os.path.join(root, "data/words.json")))
base = json.load(open(os.path.join(root, "data/layout.json")))[0]

# Page 1 keeps the words of the normal page 1 in place. Added: ↖ ↗ ↙ ↘, and ↓ where it was empty.
# Only words that belong with the key are added; "-" stays empty.
DIAGONALS = ["meli mije tonsi mama",       # ni ona sina jan mi: people
             "te - - to",                  # li la o e pi: particles
             "sewi insa anpa poka",        # lon tan tawa: where (the whole set is also on page 2)
             "weka sin majuna namako",     # ala taso en: missing, new, old, extra
             "kalama kute pu ku",          # toki nimi sitelen lipu: sound and books
             "open pini awen alasa",       # wile ken kama: begin, end, keep on, try
             "utala pakala moli kipisi",   # pana pali jo: deeds
             "suwi nasa jaki monsuta",     # pona ike lili suli: qualities
             "luka kulupu mani esun",      # mute wan tu nanpa: amounts and trade
             "suno mun pimeja kon",        # tenpo ma: day, night, sky
             "kili pan seli lete",         # moku: food, hot and cold
             "soweli waso akesi kala"]     # mu: animals
DOWN = {9: "sike", 10: "telo", 11: "pipi"}
# Page 2: [tap, ←, ↑, →, ↓, ↖, ↗, ↙, ↘]
PAGE2 = [("Body", "sijelo oko lawa uta noka - nena selo lupa"),
         ("Position", "insa monsi sewi sinpin anpa poka meso - jasima"),
         ("Colors", "kule loje jelo laso walo - - - -"),
         ("Nature", "kasi soko - kijetesantakalu kiwen - - ko -"),
         ("Objects", "poki len - supa linluwi - - - -"),
         ("Shapes", "leko palisa kiki linja - - - - -"),
         ("Love & health", "olin unpa - misikeke - - - - -"),
         ("Talk & wonder", "kokosila su wa epiku - - - - -"),
         ("Bad deeds", "powe lanpan - apeja pake - - - -")]
TWICE = {"sewi", "insa", "anpa", "poka"}
SYMBOLS = [("Digits", ["5", "4", "2", "6", "8", "1", "3", "7", "9"]),
           ("Zero & signs", ["0", "-", "+", "/", "=", "«", "»", "“", "”"]),
           ("Brackets", ["?", "(", "!", ")", "", "[", "]", "{", "}"])]
# nimisin with a glyph in nasin nanpa 4.0.2: UCSUR codepoint (Linku) → codepoint in the font
NEW = {"pake": (0xF19A0,) * 2, "apeja": (0xF19A1,) * 2, "majuna": (0xF19A2,) * 2, "powe": (0xF19A3,) * 2,
       "linluwi": (0xF19A4,) * 2, "kiki": (0xF19A5,) * 2, "su": (0xF19A6,) * 2,
       "te": (0xF19B4, 0xF199E), "to": (0xF19B5, 0xF199F), "wa": (0xF19B8, 0xF19C0)}

page1 = []
for i, k in enumerate(base):
    w = (k["w"] + [""] * 5)[:5]
    if i in DOWN:
        assert not w[4]; w[4] = DOWN[i]
    page1.append({"g": k["g"], "w": w + [x.replace("-", "") for x in DIAGONALS[i].split()]})
page2 = [{"g": g, "w": [x.replace("-", "") for x in w.split()]} for g, w in PAGE2] + [{"g": g, "w": w, "sym": 1} for g, w in SYMBOLS]
assert all(len(k["w"]) == 9 for k in page1 + page2)
used = [x for k in page1 + page2 if "sym" not in k for x in k["w"] if x]
assert {x for x in used if used.count(x) > 1} == TWICE, "a word is there twice"
missing = {w["word"] for w in words} - set(used)
assert not missing, missing
count = {w["word"]: w["count"] or 0 for w in words}
n1 = sum(bool(x) for k in page1 for x in k["w"])
share = sum(count[x] for k in page1 for x in k["w"] if x in count) / sum(count.values())
new = len(set(used) - set(count))
print("page 1:", n1, "words,", f"{share:.1%}", "| page 2:", len(used) - n1, "words | all:", len(set(used)), "of them new:", new)

# the font, with the glyphs of the new words
font = TTFont(os.path.join(root, "fonts/nasin-nanpa-4.0.2-UCSUR.otf"))
for table in font["cmap"].tables:
    if table.isUnicode() and table.format == 12:
        old = dict(table.cmap)
        for code, source in NEW.values(): table.cmap[code] = old[source]
opts = subset.Options(); opts.flavor = "woff2"; opts.layout_features = ["calt", "ccmp", "liga"]
sub = subset.Subsetter(opts)
sub.populate(unicodes=[int(w["ucsur"][2:], 16) for w in words if w["ucsur"]] + [c for c, _ in NEW.values()]
             + [0x3000, 0xF1990, 0xF1991, 0xF1992, *range(0xF1997, 0xF199E)])
sub.subset(font); font.flavor = "woff2"
buf = io.BytesIO(); font.save(buf)

s = open(os.path.join(root, "web/index.html")).read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100]); s = s.replace(a, b)
def rx(a, b):
    global s
    s, n = re.subn(a, lambda m: b, s, flags=re.S); assert n == 1, (n, a[:100])

rx(r"data:font/woff2;base64,[A-Za-z0-9+/=]+", "data:font/woff2;base64," + base64.b64encode(buf.getvalue()).decode())
rx(r"<title>.*?</title>", "<title>ilo Puliku jaki</title>")
r("<h1>ilo Puliku</h1>", "<h1>ilo Puliku jaki</h1>")
rx(r"const LAYOUT = \[.*?\];\n", "const LAYOUT = " + json.dumps([page1, page2], ensure_ascii=False) + ";\n")
r('const UCSUR = {', "const UCSUR = {" + "".join(f'"{w}": "U+{c:X}", ' for w, (c, _) in NEW.items()))
r(".key .d.pd {", """.key .d.q5 { left: 4px; top: 5px; } .key .d.q6 { right: 4px; top: 5px; }
.key .d.q7 { left: 4px; bottom: 5px; } .key .d.q8 { right: 4px; bottom: 5px; }
.key .d.lat { font-family: var(--sans) !important; font-size: 0.5rem !important; }
.key .c.lat { font-family: var(--sans) !important; font-size: 0.68rem !important; font-weight: 700 !important; }
.key.big { grid-row: span 2; }
.key.big .lk { font-size: 2.3rem; }
.sp-mode .key.sym .c { font-family: var(--sans); font-weight: 700; font-size: 1.15rem; }
.sp-mode .key.sym .d { font-family: var(--sans); font-size: 0.8rem; }
.key .d.pd {""")
# its own settings: both pages are on the same site, which would share them
s, n = re.subn(r'localStorage\.(get|set)Item\("', r'localStorage.\1Item("jaki-', s); assert n == 6, n
# directions
rx(r"function dirOf\(dx, dy\)\{.*?\n\}\n", """// 0 tap, 1 ←, 2 ↑, 3 →, 4 ↓, 5 ↖, 6 ↗, 7 ↙, 8 ↘. A diagonal is DIAG degrees wide; the others get the rest.
// A diagonal with nothing in it counts as the nearest straight flick.
const DIAG = 40;
function dirOf(dx, dy, slots){
  if (Math.hypot(dx, dy) < 18) return 0;
  const a = Math.atan2(Math.abs(dy), Math.abs(dx)) * 180 / Math.PI;
  const diagonal = (dy < 0 ? 5 : 7) + (dx < 0 ? 0 : 1);
  if (Math.abs(a - 45) < DIAG / 2 && slots[diagonal]) return diagonal;
  return Math.abs(dx) > Math.abs(dy) ? (dx < 0 ? 1 : 3) : (dy < 0 ? 2 : 4);
}
""")
r("dirOf(e.clientX - sx, e.clientY - sy)", "dirOf(e.clientX - sx, e.clientY - sy, slots)")
r("[[2, 2], [2, 1], [1, 2], [2, 3], [3, 2]];", "[[2, 2], [2, 1], [1, 2], [2, 3], [3, 2], [1, 1], [1, 3], [3, 1], [3, 3]];")
# a word without a glyph is typed in Latin letters also in sitelen pona
r("if (spOut) return insertChar(CTRL[w] || g(w) || w);", "if (spOut && g(w)) return insertChar(g(w));")
r("function insertChar(c){", """function insertSymbol(c){ if (!spOut && PUNCT.includes(c)) insertPunct(c); else insertChar(spOut && CTRL[c] || c); }
function insertChar(c){""")
# the page key takes the place of both
r("    layerKey(1),\n    layerKey(2),\n", "    layerKey(1),\n    null,\n")
r("if (i % 3 === 0) kb.appendChild(left[i / 3]);", "if (i % 3 === 0 && left[i / 3]) kb.appendChild(left[i / 3]);")
r("""  if (open && !locked) b.classList.add("soft");
""", """  if (open && !locked) b.classList.add("soft");
  b.classList.add("big");
""")
rx(r"const layerKeys = [^\n]*\n", "const layerKeys = () => LAYOUT[mode];\n")
r("slots.length < 5", "slots.length < 9")
r('b.className = "key"; b.type = "button";\n    const slots', 'b.className = "key" + (k.sym ? " sym" : ""); b.type = "button";\n    const slots')
r('''["pl","pu","pr","pd"].map((d, j) => slots[j+1] ? `<span class="d ${d}">${lab(slots[j+1])}</span>` : "").join("");
    if (word)''', '''["pl","pu","pr","pd","q5","q6","q7","q8"].map((d, j) => { const w = slots[j+1]; if (!w) return "";
        const short = word && !k.sym && !(labelSp && g(w));   // no glyph: the first letters; the whole word shows while you hold the key
        return `<span class="d ${d}${short ? " lat" : ""}">${short && w.length > 4 ? w.slice(0, 3) + "…" : lab(w)}</span>`; }).join("");
    if (k.sym) attachFlick(b, slots, v => { insertSymbol(v); if (!layerLock) go(0); }, textPop, { guide: true });
    else if (word)''')
r('<span class="c">${slots[0] ? lab(slots[0])', '<span class="c${word && !k.sym && slots[0] && !(labelSp && g(slots[0])) ? " lat" : ""}">${slots[0] ? lab(slots[0])')
r('const dirs = [t("tap"), "←", "↑", "→", "↓"];', 'const dirs = [t("tap"), "←", "↑", "→", "↓", "↖", "↗", "↙", "↘"];')
# texts
def texts(lang, names, lede, groups, notes):
    global s
    i = s.index("  tp: {" if lang == "tp" else "  en: {")
    head, part = s[:i], s[i:]
    for a, b in ((r'    lede: GUIDE\("[^"]*"\),\n', "    lede: `" + lede + "`,\n"), (r"    names: \[[^\n]*\n", "    names: " + json.dumps(names, ensure_ascii=False) + ",\n"),
                 (r"    groups: \{", "    groups: {" + groups), (r"    notes: `.*?(?=      <div>(?:nimi en nanpa|Sources))", "    notes: `" + notes + "\n")):
        part, n = re.subn(a, lambda m: b, part, count=1, flags=re.S); assert n == 1, a
    s = head + part
texts("tp", ["lipu nanpa wan · nimi pi kepeken mute", "lipu nanpa tu · sijelo, lon, ijo, nanpa", "", "ABC · sitelen Lasina"],
      "<p>nena wan li jo e nimi 9: o luka, anu o tawa e luka lon poka 8 (← ↑ → ↓ ↖ ↗ ↙ ↘). o awen luka la, nimi ale pi nena ni li kama lukin.</p>"
      "<p>lipu li tu taso. nena suli «soweli» li open e lipu nanpa tu tawa nimi wan. o tawa e luka lon ona la, lipu li awen.</p>",
      '"Nature": "ma kasi", "Love & health": "olin, misikeke", "Talk & wonder": "toki, epiku", "Bad deeds": "pali ike", "Digits": "nanpa", "Zero & signs": "nanpa ala", "Brackets": "poki sitelen", ',
      f"<div>ni li ilo jaki: ona li ken ante. lipu nanpa wan li jo e nimi {n1}, lipu nanpa tu li jo e nimi ante. nimi sin {new} li lon.</div>"
      "<div>sina awen e nena ␣ li tawa e luka la, ma pali li tawa.</div>")
texts("en", ["Page 1 · Common words", "Page 2 · Body, position, things, digits", "", "ABC · Letters"],
      "<p>Each key has nine words: tap it, or flick it in one of eight directions (← ↑ → ↓ ↖ ↗ ↙ ↘). Hold a key to see all its words.</p>"
      "<p>There are only two pages. The big key with soweli opens page 2 for one word; flick it to keep the page open.</p>", "",
      f"<div>An experiment, so the layout may change. Page 1 has {n1} words, about {share:.0%} of real toki pona text: the 57 words of the normal page 1 in the same places, and related words around them. Page 2 has the other words, digits and signs. sewi, insa, anpa and poka are on both pages. {new} words are nimisin: {', '.join(sorted(NEW))}.</div>"
      "<div>Hold the space key, then slide left or right to move the cursor.</div>")
open(os.path.join(root, "web/jaki.html"), "w").write(s)
print("web/jaki.html", len(s) // 1024, "KB")
