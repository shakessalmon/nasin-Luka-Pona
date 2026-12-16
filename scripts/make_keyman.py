# Generate the Keyman keyboard (rules, touch layout, CSS, font, help pages) from data/layout.json.
# usage: python3 scripts/make_keyman.py KEYBOARD_DIR [--version X.Y]
#   KEYBOARD_DIR: the Keyman project folder, e.g. keyman/nasin_luka_pona (its name is the keyboard id)
# The keyboard types toki pona words in Latin letters (sitelen Lasina) or as sitelen pona characters (UCSUR);
# flicking the ABC key switches between the two. Each has its own set of layers: "default", "l2", ... and
# "s_default", "s_l2", ... with the same keys.
# Needs fontTools (pip install fonttools). Build the package afterwards with kmc (see keyman/README.md).
import argparse, base64, html, io, json, os
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.tables._c_m_a_p import cmap_format_4
from fontTools.ttLib.tables._g_l_y_f import Glyph

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ap = argparse.ArgumentParser()
ap.add_argument("keyboard_dir")
ap.add_argument("--version", default="0.10")
args = ap.parse_args()
KB = args.keyboard_dir.rstrip("/")
ID = os.path.basename(KB)
SRC = os.path.join(KB, "source")
os.makedirs(os.path.join(SRC, "help"), exist_ok=True)

LAYOUT = json.load(open(os.path.join(ROOT, "data/layout.json")))
WORDS = {w["word"]: w for w in json.load(open(os.path.join(ROOT, "data/words.json")))}
glyph = lambda w: chr(int(WORDS[w]["ucsur"][2:], 16))
kmn_char = lambda w: WORDS[w]["ucsur"]          # "U+F1934" is also kmn syntax

# The key labels use a subset of nasin nanpa embedded in the keyboard as CSS (&KMW_EMBEDCSS) under this family
# name: the Keyman iPhone app did not always show the package's font file (tofu), and the embedded copy does not
# depend on it. It is not a file in the package, so it is never installed as a font.
FONT = "nasin-luka-pona-glyphs"
DIRS = ["w", "n", "e", "s"]                    # flick slots 1..4 = left, up, right, down

# sronhatie (Thumb-Key's English layout) with 4-way flicks, as in the app
ABC = [["s","","","w","j"],["r","","","","g"],["o","u","","","b"],["n","","","m",""],["h","k","q","p","x"],["a","l","","",""],
       ["t","","v","c",""],["i","","f","z",""],["e","d","y","",""],["case","-","~","*","%"],["'","\"","(",")",""],["@","#","/","&","_"]]
SYM_ID = {"-":"hyphen","~":"tilde","*":"star","%":"percent","'":"apos","\"":"quote","(":"lparen",")":"rparen",
          "@":"at","#":"hash","/":"slash","&":"amp","_":"under"}
# punctuation key [tap, left, up, (right unused), down] and the space key's colon: (Latin output, label),
# (sitelen pona output, label). sitelen pona text uses the ideographic full stop and comma with variation
# selector 1, as the other sitelen pona keyboards do.
PUNCT = {"period": (".", "U+3002 U+FE01", "。"), "comma": (",", "U+3001 U+FE01", "、"),
         "question": ("?", "'?'", "?"), "excl": ("!", "'!'", "!"), "colon": (":", "':'", ":")}
def pkey(name, sp):                              # (key id, label)
    lat, _, lab = PUNCT[name]
    return ("T_sp_" + name, lab) if sp else ("T_" + name, lat)
# sitelen pona control characters (UCSUR), labelled with the characters the nasin nanpa font uses for them
CTRL = {"T_cart_open": ("U+F1990", "["), "T_cart_close": ("U+F1991", "]"),
        "T_long_open": ("U+F1997", "("), "T_long_close": ("U+F1998", ")"),
        "T_rev_open": ("U+F199A", "{"), "T_rev_close": ("U+F199B", "}")}
CTRL_ID = {lab: k for k, (_, lab) in CTRL.items()}
# In sitelen pona, the empty bottom row of layer 3 has them: tap ( { [ to start, flick → ) } ] to end; and the colon
CTRL_ROW = [["(", "", "", ")", ""], ["{", "", "", "}", ""], ["[", "", ":", "]", ""]]

def kid(s, letters=False, sp=False):
    if s == "case": return "T_case"
    if letters and len(s) == 1 and s.isalpha(): return "T_l_" + s   # a, e, n and o are also words
    if s in WORDS: return ("T_sp_" if sp else "T_") + s
    if sp and s in CTRL_ID: return CTRL_ID[s]
    if sp and s == ":": return "T_sp_colon"
    return "T_s_" + SYM_ID[s]

# ---- fonts: TrueType outlines (Keyman's docs expect .ttf) and a basic cmap.
# The embedded key label font is fonts/nasin-nanpa-subset.otf. The package has one font file: the whole
# UCSUR-only nasin nanpa (no Latin ligatures, so Latin text stays Latin), with its cartouches and long glyphs.
# It is the OSK font and the display font, which the Keyman app shows its text in and offers to install.
# (Two font files would both be named "nasin-nanpa" inside, and Windows cannot install both.)
DISPLAY_SRC, DISPLAY_FILE = "fonts/nasin-nanpa-4.0.2-UCSUR.otf", "nasin-nanpa-UCSUR.ttf"
def make_font(src=os.path.join(ROOT, "fonts/nasin-nanpa-subset.otf"), dst=None):
    f = TTFont(src, recalcTimestamp=False)   # same file on every run
    gs, order = f.getGlyphSet(), f.getGlyphOrder()
    glyf = newTable("glyf"); glyf.glyphOrder = order; glyf.glyphs = {}
    for name in order:
        pen = TTGlyphPen(gs)
        gs[name].draw(Cu2QuPen(pen, max_err=1.0, reverse_direction=True))
        glyf[name] = pen.glyph()
    f["glyf"], f["loca"] = glyf, newTable("loca")
    m = f["maxp"] = newTable("maxp")
    m.tableVersion, m.numGlyphs = 0x00010000, len(order)
    for a in ("maxPoints","maxContours","maxCompositePoints","maxCompositeContours","maxZones","maxTwilightPoints",
              "maxStorage","maxFunctionDefs","maxInstructionDefs","maxStackElements","maxSizeOfInstructions",
              "maxComponentElements","maxComponentDepth"):
        setattr(m, a, 0)
    m.maxZones = 1
    f["head"].glyphDataFormat = 0
    post = f["post"]; post.formatType, post.extraNames, post.mapping = 2.0, [], {}
    del f["CFF "]
    f.sfntVersion = "\x00\x01\x00\x00"
    # The subset only has supplementary-plane characters, so it had format 12 tables only; most fonts also
    # carry a format 4 table, so add one with a space.
    if "space" not in f.getGlyphOrder():
        f.setGlyphOrder(f.getGlyphOrder() + ["space"])
        f["glyf"].glyphs["space"] = Glyph(); f["glyf"].glyphOrder = f.getGlyphOrder()
        f["hmtx"].metrics["space"] = (f["head"].unitsPerEm // 2, 0)
    mapping = dict(f.getBestCmap()); mapping.setdefault(0x20, "space")
    f["cmap"].tables = [t for t in f["cmap"].tables if t.format != 4]
    for t in f["cmap"].tables:
        if t.format == 12: t.cmap.setdefault(0x20, "space")
    for plat, enc in ((0, 3), (3, 1)):
        t = cmap_format_4(4); t.platformID, t.platEncID, t.language = plat, enc, 0
        t.cmap = {cp: g for cp, g in mapping.items() if cp <= 0xFFFF}
        f["cmap"].tables.append(t)
    f["cmap"].tables.sort(key=lambda t: (t.platformID, t.platEncID, t.format))
    buf = io.BytesIO(); f.save(buf)
    if dst:
        open(os.path.join(SRC, dst), "wb").write(buf.getvalue())
    return buf.getvalue()

# ---- touch layout
def wordkey(slots, nxt=None, letters=False, sp=False):
    def sub(s):
        k = {"id": kid(s, letters, sp), "text": "a/A" if s == "case" else (s if letters or s not in WORDS else glyph(s))}
        if nxt: k["nextlayer"] = nxt
        return k
    key = sub(slots[0]) if slots[0] else {"id": "T_empty", "text": ""}
    fl = {d: sub(s) for d, s in zip(DIRS, slots[1:]) if s}
    if fl: key["flick"] = fl
    return key

def side(id_, text, flick=None, nxt=None, sp=1, here=None):
    # No per-key "font": a key that names a font family the app has not registered shows tofu.
    k = {"id": id_, "text": text, "width": 70}
    if sp: k["sp"] = sp
    if nxt: k["nextlayer"] = nxt
    if flick:
        k["flick"] = {}
        for d, (fid, ftext, fnxt) in flick.items():
            s = {"id": fid, "text": ftext}
            if fnxt or here: s["nextlayer"] = fnxt or here
            k["flick"][d] = s
    return k

def layer(mode, keys12, sp):
    """mode: default (layer 1), l2, l2k (kept open), l3, l3k, abc; sp: the sitelen pona set of layers"""
    L = lambda m: "s_" + m if sp else m
    lid = L(mode)
    word_next = L("default") if mode in ("l2", "l3") else None   # layers 2 and 3 are for one word unless kept open
    # ABC: tap = letters; flick any way = switch the output to the other script (its name shows above the key).
    # sp=0 so that the flicks work.
    to_other = ("T_to_lat", "lasina", "default") if sp else ("T_to_sp", glyph("sitelen") + glyph("pona"), "s_default")
    left = [
        side("T_back", glyph("toki"), nxt=L("default"), sp=2) if mode == "abc" else
        side("T_abc", "ABC", nxt=L("abc"), sp=0, flick={d: to_other for d in "nwes"}),
        # tap = the layer for one word, flick any way = keep it open.
        # sp=0: Keyman ignores flicks on special (sp) keys that switch layers.
        side("T_back2" if mode in ("l2", "l2k") else "T_l2", glyph("toki") if mode in ("l2", "l2k") else glyph("soweli"),
             flick={d: ("T_keep2", glyph("soweli"), L("l2k")) for d in "nwes"},
             nxt=L("default") if mode in ("l2", "l2k") else L("l2"), here=lid, sp=0),
        side("T_back3" if mode in ("l3", "l3k") else "T_l3", glyph("toki") if mode in ("l3", "l3k") else glyph("poki"),
             flick={d: ("T_keep3", glyph("poki"), L("l3k")) for d in "nwes"},
             nxt=L("default") if mode in ("l3", "l3k") else L("l3"), here=lid, sp=0),
        {"id": "K_LOPT", "text": "*Menu*", "sp": 1, "width": 70},
    ]
    per, com, que, exc, col = (pkey(n, sp) for n in ("period", "comma", "question", "excl", "colon"))
    # space: tap = space, ↓ = delete the last word (Keyman ignores flicks on K_BKSP); ← ↑ → = colon, or in
    # sitelen pona ← [ ↑ ] start and end a cartouche (names); not → on this edge column, it is hard to flick
    space_fl = ({"w": {"id": "T_cart_open", "text": "["}, "n": {"id": "T_cart_close", "text": "]"}} if sp else
                {d: {"id": col[0], "text": col[1]} for d in ("w", "n", "e")})
    right = [
        {"id": "K_BKSP", "text": "*BkSp*", "sp": 1, "width": 70},
        {"id": "T_space", "text": "␣", "sp": 1, "width": 70,
         "flick": {**space_fl, "s": {"id": "T_delword", "text": "⌫"}}},
        {"id": per[0], "text": per[1], "sp": 1, "width": 70,
         "flick": {"w": {"id": com[0], "text": com[1]}, "n": {"id": que[0], "text": "?"},
                   "s": {"id": exc[0], "text": "!"}}},
        {"id": "K_ENTER", "text": "*Enter*", "sp": 1, "width": 70},
    ]
    if sp and mode in ("l3", "l3k"):
        keys12 = keys12[:9] + CTRL_ROW
    rows = [{"id": r + 1, "key": [left[r]] + [wordkey(keys12[r*3+c], word_next, mode == "abc", sp) for c in range(3)] + [right[r]]}
            for r in range(4)]
    return {"id": lid, "row": rows}

g = lambda l: [k["w"] for k in LAYOUT[l]]
LAYERS = [layer(m, keys, sp) for sp in (False, True)
          for m, keys in (("default", g(0)), ("l2", g(1)), ("l2k", g(1)), ("l3", g(2)), ("l3k", g(2)), ("abc", ABC))]
plat = {"font": FONT, "fontsize": "1.2em", "layer": LAYERS, "defaultHint": "none"}
# one layout: Keyman uses the phone layout on tablets too
json.dump({"phone": plat}, open(os.path.join(SRC, ID + ".keyman-touch-layout"), "w"),
          ensure_ascii=False, indent=1)

# ---- rules
words = sorted({w for l in LAYOUT for k in l for w in k["w"] if w})
letters = "abcdefghijklmnopqrstuvwxyz"
name = "nasin Luka Pona"
out = []; w = out.append
w(f"c {name}: a flick keyboard for toki pona. One tap or flick types one whole word,")
w("c in Latin letters or as a sitelen pona character (UCSUR).")
w("c Generated from data/layout.json by scripts/make_keyman.py in https://github.com/shakessalmon/nasin-Luka-Pona")
w(f"store(&NAME) '{name}'")
w("store(&COPYRIGHT) '© shakessalmon'")
w("store(&VERSION) '17.0'")
w(f"store(&KEYBOARDVERSION) '{args.version}'")
w("store(&TARGETS) 'mobile'")
w(f"store(&LAYOUTFILE) '{ID}.keyman-touch-layout'")
w(f"store(&KMW_EMBEDCSS) '{ID}.css'")
w("")
w("c the output the keyboard was last switched to: '1' = sitelen pona; kept between uses")
w("store(spmode) '0'")
w("")
w("begin Unicode > use(main)")
w("begin NewContext > use(newcontext)")
w("")
w("c sitelen pona characters, and the control characters (cartouche, long glyph)")
w("store(spchar) " + " ".join(kmn_char(x) for x in words) + " " + " ".join(c for c, _ in CTRL.values()))
w("store(full_stop) U+3002 U+FE01")
w("store(comma) U+3001 U+FE01")
w("c characters after which a Latin word or a name needs a space first")
w("store(nonspace) 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,?!:;' '\"' \"'()-~*%@#/&_\" "
  "U+3002 U+3001 U+FE01 outs(spchar)")
w(f"store(lower) '{letters}'")
w(f"store(upper) '{letters.upper()}'")
w(f"store(letter) '{letters}{letters.upper()}'")
w("store(mark) '.,?!:'")
w("")
w("c a new text field opens in the output last used")
w("group(newcontext) readonly")
w("if(spmode = '1') > layer('s_default')")
w("")
w("group(main) using keys")
w("")
w("c switching the output (the layer comes from the touch layout)")
w("+ [T_to_sp] > set(spmode = '1') save(spmode)")
w("+ [T_to_lat] > set(spmode = '0') save(spmode)")
w("")
w("c Latin words: a space before the word if needed, and one after it")
for x in words:
    w(f"any(nonspace) + [T_{x}] > context ' {x} '")
    w(f"+ [T_{x}] > '{x} '")
w("")
w("c sitelen pona words: the character, written without spaces as in other sitelen pona text")
for x in words:
    w(f"+ [T_sp_{x}] > {kmn_char(x)}")
for k, (c, _) in CTRL.items():
    w(f"+ [{k}] > {c}")
w("")
w("c ABC: a letter that starts a word is capitalized (names are)")
for c in letters:
    w(f"any(nonspace) + [T_l_{c}] > context '{c}'")
    w(f"+ [T_l_{c}] > '{c.upper()}'")
for s_, i in SYM_ID.items():
    w(f"+ [T_s_{i}] > " + ("'\"'" if s_ == '"' else ('"\'"' if s_ == "'" else f"'{s_}'")))
w("any(lower) + [T_case] > index(upper, 1)")
w("any(upper) + [T_case] > index(lower, 1)")
w("+ [T_case] > nul")
w("")
w("c Latin punctuation goes right after the word: drop the space that was added")
for n in PUNCT:
    lat = PUNCT[n][0]
    w(f"' ' + [T_{n}] > '{lat}' ' '")
    w(f"+ [T_{n}] > '{lat}' ' '")
w("c sitelen pona punctuation; backspacing over the full stop or the comma deletes both of its characters")
for n in PUNCT:
    w(f"+ [T_sp_{n}] > {PUNCT[n][1]}")
w("outs(full_stop) + [K_BKSP] > nul")
w("outs(comma) + [K_BKSP] > nul")
w("+ [T_space] > ' '")
w("")
w("c space ↓: delete the last word and its space, punctuation mark, name or sitelen pona character")
w("any(spchar) + [T_delword] > nul")
w("outs(full_stop) + [T_delword] > nul")
w("outs(comma) + [T_delword] > nul")
for n in range(15, 0, -1):                       # kijetesantakalu is the longest word at 15 letters
    ctx = " ".join(["any(letter)"] * n)
    w(f"{ctx} any(mark) ' ' + [T_delword] > nul")  # a word with the punctuation after it
    w(f"{ctx} any(mark) + [T_delword] > nul")
    w(f"{ctx} ' ' + [T_delword] > nul")
    w(f"{ctx} + [T_delword] > nul")
w("any(mark) ' ' + [T_delword] > nul")
w("any(mark) + [T_delword] > nul")
w("' ' + [T_delword] > nul")
w("+ [T_delword] > nul")
w("")
w("c layer keys only switch layers (nextlayer in the touch layout)")
for k in ("T_abc", "T_back", "T_l2", "T_l3", "T_back2", "T_back3", "T_keep2", "T_keep3", "T_empty"):
    w(f"+ [{k}] > nul")
open(os.path.join(SRC, ID + ".kmn"), "w").write("\n".join(out) + "\n")

# ---- CSS: the embedded font, and small labels for each key's flicks, as in the app
def flick_css():
    where = {"n": ".kmw-key#{}::before", "s": ".kmw-key#{}::after", "w": "#{} .kmw-key-text::before", "e": "#{} .kmw-key-text::after"}
    css_text = lambda t: '"' + "".join(c if c.isascii() and c.isalnum() else "\\%X " % ord(c) for c in t) + '"'
    rules, used = [], {d: [] for d in "nswe"}
    for lay in LAYERS:
        for row in lay["row"]:
            for k in row["key"]:
                if "flick" not in k or k["id"] in ("T_l2", "T_l3", "T_back2", "T_back3"):
                    continue                              # those flicks only keep the layer open
                for d, sub in k["flick"].items():
                    if k["id"] == "T_abc" and d != "n":
                        continue                          # every flick switches the output; one label shows it
                    if k["id"] == "T_space" and d in ("n", "e") and not lay["id"].startswith("s_"):
                        continue                          # the space key shows one colon (left) and the word delete (down)
                    sel = where[d].format(lay["id"] + "-" + k["id"])
                    used[d].append(sel)
                    rules.append(sel + " { content: " + css_text(sub["text"]) + "; }")
    # Keyman's touch layouts allow one hint per key, so the labels use ::before/::after of the key (up, down)
    # and of its label (left, right), only on keys that have the flick: Keyman's own .kmw-key::before is an
    # invisible centering strut that the other keys keep.
    # Sizes follow each key's height (container query units): the Keyman app sets the keyboard height, and on
    # an iPhone the keys are flat. The glyph takes the middle band and the labels the edges, so they do not meet.
    common = (f'position: absolute; font-family: "{FONT}", sans-serif; font-size: 0.5em; font-size: 20cqh; line-height: 1; '
              'opacity: 0.6; pointer-events: none; white-space: nowrap; visibility: visible; '
              'display: block; height: auto; max-width: none; vertical-align: baseline;')
    place = {"n": "top: 6cqh; left: 0; right: 0; text-align: center;",
             "s": "bottom: 6cqh; left: 0; right: 0; text-align: center;",
             "w": "left: 7cqw; top: 50%; transform: translateY(-50%);",
             "e": "right: 7cqw; top: 50%; transform: translateY(-50%);"}
    keys = sorted({s.split("::")[0].split(" ")[0].replace(".kmw-key#", "#") for d in used for s in used[d]})
    head = [",\n".join(".kmw-key" + k for k in keys) + " {\n  container-type: size;\n}",
            ",\n".join(k + " .kmw-key-text" for k in keys) + " {\n  font-size: 36cqh !important;\n}"]
    head += [",\n".join(used[d]) + " {\n  " + common + " " + place[d] + "\n}" for d in "nswe" if used[d]]
    return "/* flick labels */\n" + "\n".join(head + rules) + "\n"

data = base64.b64encode(make_font()).decode()
make_font(os.path.join(ROOT, DISPLAY_SRC), DISPLAY_FILE)
open(os.path.join(SRC, ID + ".css"), "w").write(f"""/* The sitelen pona key labels use this embedded font (nasin nanpa by jan Itan, MIT License). */
@font-face {{
  font-family: "{FONT}";
  src: url(data:font/ttf;base64,{data}) format("truetype");
}}
/* Not !important: keys whose labels use Keyman's own icon font (backspace, enter, globe) set it inline and keep it. */
.kmw-key-text, .kmw-keytip-cap, .kmw-keytip-tip {{
  font-family: "{FONT}", sans-serif;
}}
""" + flick_css())

# ---- help: welcome.htm (in the package) and help/ID.php (help.keyman.com), with the layout as tables
DIRNAME = ["tap", "←", "↑", "→", "↓"]
def tables():
    names = ["Layer 1 · common words", "Layer 2 · nature, body, people", "Layer 3 · position, objects"]
    h = []
    for n, lay in enumerate(LAYOUT):
        h.append(f"<h3>{names[n]}</h3>\n<table>\n<tr><th>Key</th>" + "".join(f"<th>{d}</th>" for d in DIRNAME) + "</tr>")
        for k in lay:
            if not any(k["w"]): continue
            cells = "".join(f'<td><span class="sp">{glyph(x)}</span> {x}</td>' if x else "<td></td>" for x in k["w"])
            h.append(f"<tr><td>{html.escape(k['g'])}</td>{cells}</tr>")
        h.append("</table>")
    return "\n".join(h)

BODY = f"""<p>A flick keyboard for toki pona, modeled on the Japanese 12-key flick pad.
One tap or one flick types one whole word, in Latin letters (sitelen Lasina) or as a sitelen pona character (UCSUR).</p>
<ul>
<li>Tap a key for the word in the middle; flick left, up, right or down for the words around it.
The small glyphs around each key show its flicks.</li>
<li>Related words share a key, and most words sit in the direction their glyph points
(mi ↓, sina ↑, ona ←, lili ← / suli →).</li>
<li>Left column: ABC (letters for names; flick it to switch the output) · layer 2 · layer 3 · next keyboard.
Tap layer 2 or 3 for one word, then the keyboard goes back to layer 1; flick the key to keep the layer open.</li>
<li>Right column: backspace · space (flick ↓ to delete the last word; ←, ↑ or → for a colon) ·
punctuation (tap for a full stop; ← comma, ↑ question mark, ↓ exclamation mark) · enter.</li>
<li>Flick the ABC key any way to switch between Latin letters and sitelen pona.
The name of the other script shows above the key: <span class="sp">{glyph("sitelen")}{glyph("pona")}</span> (sitelen pona) or lasina.
A new text field opens in the output you used last.</li>
</ul>
<h2>sitelen pona</h2>
<p>sitelen pona text uses the UCSUR encoding, and needs a font that supports it to appear correctly.
This package includes nasin nanpa (UCSUR version) for the text: the Keyman app shows its text in it,
and can install it on the device for other apps. Words are written without spaces.</p>
<ul>
<li>Cartouche (for a name): flick the space key ← <b>[</b> to start it and ↑ <b>]</b> to end it.</li>
<li>Long glyphs: the bottom row of layer 3 has <b>(</b> <b>{{</b> <b>[</b>; tap to start, flick → for <b>)</b> <b>}}</b> <b>]</b> to end.
Flick its <b>[</b> key ↑ for a colon.</li>
<li>Tap <b>(</b> after a glyph to start its long form, and <b>)</b> after the words under it.
This works with pi, a, alasa, anu, awen, kama, ken, kepeken, lon, nanpa, open, pini, sona, tawa, wile and n
in nasin nanpa. Example: pi ( lukin pona ). Other fonts have other long glyphs:
sitelen seli kiwen, for example, also stretches ala, forward, back or both ways ({{ wile }} ala ( wile )).</li>
<li>Tap <b>{{</b> to start the reverse long form, and <b>}}</b> before la.
Example: {{ tenpo ni }} la.</li>
</ul>
<p>Source and the web version: <a href="https://github.com/shakessalmon/nasin-Luka-Pona">github.com/shakessalmon/nasin-Luka-Pona</a>.
Made by jan Sake and ilo Claude. Font: nasin nanpa by jan Itan (MIT License).</p>
<h2>Layout</h2>
{tables()}
"""
STYLE = f"""p, li, table {{ font: 11pt sans-serif; }}
th, td {{ padding: 2px 1em 2px 0; text-align: left; }}
@font-face {{ font-family: "{FONT}"; src: url(data:font/ttf;base64,{data}) format("truetype"); }}
.sp {{ font-family: "{FONT}"; font-size: 1.4em; }}"""
open(os.path.join(SRC, "welcome.htm"), "w").write(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{name}</title>
<style>
{STYLE}
</style>
</head>
<body>
<h1>{name}</h1>
{BODY}</body>
</html>
""")
open(os.path.join(SRC, "help", ID + ".php"), "w").write(f"""<?php
  $pagetitle = '{name}';
  $pagestyle = <<<END
{STYLE}
END;
  require_once('header.php');
?>
{BODY}""")
print(ID, "words", len(words), "layers", [l["id"] for l in LAYERS], "rules", sum(1 for l in out if ">" in l))
