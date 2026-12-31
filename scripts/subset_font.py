# Subset nasin nanpa to the glyphs listed in data/words.json.
# usage: python3 scripts/subset_font.py SOURCE OUT [OUT ...]
#   SOURCE: nasin-nanpa-4.0.2-UCSUR.otf (or an existing subset, e.g. fonts/nasin-nanpa-subset.woff2)
#   OUT:    .otf for iOS and Android (the words only), .woff2 for the web version
#           (also the cartouche, long glyph and punctuation characters, and the rules that join them)
import json, os, sys
from fontTools import subset
from fontTools.ttLib import TTFont

root = os.path.join(os.path.dirname(__file__), "..")
words = json.load(open(os.path.join(root, "data/words.json")))
cps = [int(w["ucsur"][2:], 16) for w in words if w["ucsur"]]

CONTROLS = [0x3000, 0xF1990, 0xF1991, 0xF1992, *range(0xF1997, 0xF199E)]

for out in sys.argv[2:]:
    font = TTFont(sys.argv[1])
    opts = subset.Options()
    opts.flavor = "woff2" if out.endswith(".woff2") else None
    web = opts.flavor == "woff2"
    # iOS, Android: one glyph per codepoint, no alternates or ligatures pulled in
    opts.layout_features = ["calt", "ccmp", "liga"] if web else []
    sub = subset.Subsetter(opts)
    sub.populate(unicodes=cps + CONTROLS if web else cps)
    sub.subset(font)
    font.flavor = opts.flavor
    font.save(out)
    print(out, len(font.getBestCmap()), "glyphs")
