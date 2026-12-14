# Generate the Keyman keyboard (rules, touch layout, CSS, font, help pages) from data/layout.json.
# usage: python3 scripts/make_keyman.py KEYBOARD_DIR [--ucsur] [--version X.Y]
#   KEYBOARD_DIR: the Keyman project folder, e.g. keyman/nasin_luka_pona (its name is the keyboard id)
#   --ucsur: type sitelen pona characters (UCSUR); by default the keyboard types toki pona words in Latin letters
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
ap.add_argument("--ucsur", action="store_true")
ap.add_argument("--version", default="0.7")
args = ap.parse_args()
KB = args.keyboard_dir.rstrip("/")
ID = os.path.basename(KB)
UCSUR = args.ucsur
SRC = os.path.join(KB, "source")
os.makedirs(os.path.join(SRC, "help"), exist_ok=True)

LAYOUT = json.load(open(os.path.join(ROOT, "data/layout.json")))
WORDS = {w["word"]: w for w in json.load(open(os.path.join(ROOT, "data/words.json")))}
glyph = lambda w: chr(int(WORDS[w]["ucsur"][2:], 16))
kmn_char = lambda w: WORDS[w]["ucsur"]          # "U+F1934" is also kmn syntax

# The font is embedded in the keyboard as CSS (&KMW_EMBEDCSS) under this family name: the Keyman iPhone app
# did not always show the package's font file (tofu), and the embedded copy does not depend on it.
FONT = "nasin-luka-pona-glyphs"
FONT_FILE = "nasin-nanpa-subset.ttf"
DIRS = ["w", "n", "e", "s"]                    # flick slots 1..4 = left, up, right, down

# sronhatie (Thumb-Key's English layout) with 4-way flicks, as in the app
ABC = [["s","","","w","j"],["r","","","","g"],["o","u","","","b"],["n","","","m",""],["h","k","q","p","x"],["a","l","","",""],
       ["t","","v","c",""],["i","","f","z",""],["e","d","y","",""],["case","-","~","*","%"],["'","\"","(",")",""],["@","#","/","&","_"]]
SYM_ID = {"-":"hyphen","~":"tilde","*":"star","%":"percent","'":"apos","\"":"quote","(":"lparen",")":"rparen",
          "@":"at","#":"hash","/":"slash","&":"amp","_":"under"}
# punctuation key [tap, left, up, (right unused), down] and the space key's colon; UCSUR text uses the
# ideographic full stop and comma with variation selector 1, as the other sitelen pona keyboards do
PUNCT = [("T_period", "U+3002 U+FE01", "。", "."), ("T_comma", "U+3001 U+FE01", "、", ","),
         ("T_question", "'?'", "?", "?"), ("T_excl", "'!'", "!", "!"), ("T_colon", "':'", ":", ":")]
P = {k: (u if UCSUR else f"'{l}'", t if UCSUR else l) for k, u, t, l in PUNCT}

def kid(s):
    if s in WORDS: return "T_" + s
    if s == "case": return "T_case"
    if len(s) == 1 and s.isalpha(): return "T_l_" + s
    return "T_s_" + SYM_ID[s]

# ---- font: TrueType outlines (Keyman's docs expect .ttf) and a basic cmap, from fonts/nasin-nanpa-subset.otf
def make_font():
    f = TTFont(os.path.join(ROOT, "fonts/nasin-nanpa-subset.otf"))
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
    f.setGlyphOrder(f.getGlyphOrder() + ["space"])
    f["glyf"].glyphs["space"] = Glyph(); f["glyf"].glyphOrder = f.getGlyphOrder()
    f["hmtx"].metrics["space"] = (f["head"].unitsPerEm // 2, 0)
    mapping = dict(f.getBestCmap()); mapping[0x20] = "space"
    for t in f["cmap"].tables:
        if t.format == 12: t.cmap[0x20] = "space"
    for plat, enc in ((0, 3), (3, 1)):
        t = cmap_format_4(4); t.platformID, t.platEncID, t.language = plat, enc, 0
        t.cmap = {cp: g for cp, g in mapping.items() if cp <= 0xFFFF}
        f["cmap"].tables.append(t)
    f["cmap"].tables.sort(key=lambda t: (t.platformID, t.platEncID, t.format))
    buf = io.BytesIO(); f.save(buf)
    open(os.path.join(SRC, FONT_FILE), "wb").write(buf.getvalue())
    return buf.getvalue()

# ---- touch layout
def wordkey(slots, nxt=None, letters=False):
    def sub(s):
        k = {"id": kid(s), "text": "a/A" if s == "case" else (s if letters else glyph(s))}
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

def layer(lid, keys12, mode):
    """mode: l1, l2, l2k (kept open), l3, l3k, abc"""
    word_next = "default" if mode in ("l2", "l3") else None   # layers 2 and 3 are for one word unless kept open
    left = [
        side("T_back" if mode == "abc" else "T_abc", glyph("toki") if mode == "abc" else "ABC",
             nxt="default" if mode == "abc" else "abc", sp=2 if mode == "abc" else 1),
        # tap = the layer for one word, flick any way = keep it open.
        # sp=0: Keyman ignores flicks on special (sp) keys that switch layers.
        side("T_back2" if mode in ("l2", "l2k") else "T_l2", glyph("toki") if mode in ("l2", "l2k") else glyph("soweli"),
             flick={d: ("T_keep2", glyph("soweli"), "l2k") for d in "nwes"},
             nxt="default" if mode in ("l2", "l2k") else "l2", here=lid, sp=0),
        side("T_back3" if mode in ("l3", "l3k") else "T_l3", glyph("toki") if mode in ("l3", "l3k") else glyph("poki"),
             flick={d: ("T_keep3", glyph("poki"), "l3k") for d in "nwes"},
             nxt="default" if mode in ("l3", "l3k") else "l3", here=lid, sp=0),
        {"id": "K_LOPT", "text": "*Menu*", "sp": 1, "width": 70},
    ]
    right = [
        {"id": "K_BKSP", "text": "*BkSp*", "sp": 1, "width": 70},
        # space: tap = space, ↓ = delete the last word (Keyman ignores flicks on K_BKSP), ← ↑ → = colon
        {"id": "T_space", "text": "␣", "sp": 1, "width": 70,
         "flick": {**{d: {"id": "T_colon", "text": P["T_colon"][1]} for d in ("w", "n", "e")},
                   "s": {"id": "T_delword", "text": "⌫"}}},
        {"id": "T_period", "text": P["T_period"][1], "sp": 1, "width": 70,
         "flick": {"w": {"id": "T_comma", "text": P["T_comma"][1]}, "n": {"id": "T_question", "text": "?"},
                   "s": {"id": "T_excl", "text": "!"}}},
        {"id": "K_ENTER", "text": "*Enter*", "sp": 1, "width": 70},
    ]
    rows = [{"id": r + 1, "key": [left[r]] + [wordkey(keys12[r*3+c], word_next, mode == "abc") for c in range(3)] + [right[r]]}
            for r in range(4)]
    return {"id": lid, "row": rows}

g = lambda l: [k["w"] for k in LAYOUT[l]]
LAYERS = [layer("default", g(0), "l1"), layer("l2", g(1), "l2"), layer("l2k", g(1), "l2k"),
          layer("l3", g(2), "l3"), layer("l3k", g(2), "l3k"), layer("abc", ABC, "abc")]
plat = {"font": FONT, "fontsize": "1.2em", "layer": LAYERS, "defaultHint": "none"}
json.dump({"phone": plat, "tablet": plat}, open(os.path.join(SRC, ID + ".keyman-touch-layout"), "w"),
          ensure_ascii=False, indent=1)

# ---- rules
words = sorted({w for l in LAYOUT for k in l for w in k["w"] if w})
letters = "abcdefghijklmnopqrstuvwxyz"
name = "Sitelen Pona (nasin Luka Pona, UCSUR)" if UCSUR else "nasin Luka Pona"
out = []; w = out.append
w(f"c {name}: a flick keyboard for toki pona. One tap or flick types one whole word.")
w("c Generated from data/layout.json by scripts/make_keyman.py in https://github.com/shakessalmon/nasin-Luka-Pona")
w(f"store(&NAME) '{name}'")
w("store(&COPYRIGHT) '© shakessalmon'")
w("store(&VERSION) '17.0'")
w(f"store(&KEYBOARDVERSION) '{args.version}'")
w("store(&TARGETS) 'mobile tablet'")
w(f"store(&LAYOUTFILE) '{ID}.keyman-touch-layout'")
w(f"store(&KMW_EMBEDCSS) '{ID}.css'")
w("")
w("begin Unicode > use(main)")
w("")
w("c characters after which a Latin word or a name needs a space first")
w("store(nonspace) 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,?!:;' '\"' \"'()-~*%@#/&_\"")
w(f"store(lower) '{letters}'")
w(f"store(upper) '{letters.upper()}'")
w(f"store(letter) '{letters}{letters.upper()}'")
w("store(mark) '.,?!:'")
if UCSUR:
    w("store(glyphs) " + " ".join(kmn_char(x) for x in words))
    w("store(full_stop) U+3002 U+FE01")
    w("store(comma) U+3001 U+FE01")
w("")
w("group(main) using keys")
w("")
if UCSUR:
    w("c words: the sitelen pona character, written without spaces as in other sitelen pona text")
    for x in words:
        w(f"+ [T_{x}] > {kmn_char(x)}")
else:
    w("c words: a space before the word if needed, and one after it")
    for x in words:
        w(f"any(nonspace) + [T_{x}] > context ' {x} '")
        w(f"+ [T_{x}] > '{x} '")
w("")
w("c ABC: a letter that starts a word is capitalized (names are)")
for c in letters:
    w(f"any(nonspace) + [T_l_{c}] > context '{c}'")
    w(f"+ [T_l_{c}] > '{c.upper()}'")
for s, i in SYM_ID.items():
    w(f"+ [T_s_{i}] > " + ("'\"'" if s == '"' else ('"\'"' if s == "'" else f"'{s}'")))
w("any(lower) + [T_case] > index(upper, 1)")
w("any(upper) + [T_case] > index(lower, 1)")
w("+ [T_case] > nul")
w("")
if UCSUR:
    w("c punctuation; backspacing over the full stop or the comma deletes both of its characters")
    for k in ("T_period", "T_comma", "T_question", "T_excl", "T_colon"):
        w(f"+ [{k}] > {P[k][0]}")
    w("outs(full_stop) + [K_BKSP] > nul")
    w("outs(comma) + [K_BKSP] > nul")
else:
    w("c punctuation goes right after the word: drop the space that was added")
    for k in ("T_period", "T_comma", "T_question", "T_excl", "T_colon"):
        w(f"' ' + [{k}] > {P[k][0]} ' '")
        w(f"+ [{k}] > {P[k][0]} ' '")
w("+ [T_space] > ' '")
w("")
w("c space ↓: delete the last word" + (" (one character), punctuation mark or name" if UCSUR else " and its space"))
if UCSUR:
    w("any(glyphs) + [T_delword] > nul")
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
                    if k["id"] == "T_space" and d in ("n", "e"):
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
One tap or one flick types one whole word{" as a sitelen pona character (UCSUR)" if UCSUR else ""}.</p>
<ul>
<li>Tap a key for the word in the middle; flick left, up, right or down for the words around it.
The small glyphs around each key show its flicks.</li>
<li>Related words share a key, and most words sit in the direction their glyph points
(mi ↓, sina ↑, ona ←, lili ← / suli →).</li>
<li>Left column: ABC (letters for names) · layer 2 · layer 3 · next keyboard.
Tap layer 2 or 3 for one word, then the keyboard goes back to layer 1; flick the key to keep the layer open.</li>
<li>Right column: backspace · space (flick ↓ to delete the last word; ←, ↑ or → for a colon) ·
punctuation (tap for a full stop; ← comma, ↑ question mark, ↓ exclamation mark) · enter.</li>
</ul>
{"<p>sitelen pona text needs a font that supports the UCSUR encoding to appear correctly in other apps.</p>" if UCSUR else ""}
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
print(ID, "words", len(words), "layers", [l["id"] for l in LAYERS], "rules", sum(1 for l in out if ">" in l), "ucsur" if UCSUR else "latin")
