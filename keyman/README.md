# Keyman keyboard

`sp_nasin_luka_pona_ucsur/` is nasin Luka Pona as a [Keyman](https://keyman.com) keyboard project.
It types sitelen pona characters (UCSUR), like the other sitelen pona keyboards in Keyman
(Wakalito, Pochin, Lentan), and runs in the Keyman apps for iPhone, iPad and Android and in Keyman for the web.
It needs Keyman 17 or later (flick gestures).

The folder follows the layout of the [keymanapp/keyboards](https://github.com/keymanapp/keyboards) repository,
where it would go as `experimental/s/sp_nasin_luka_pona_ucsur/`
(keyboards that type Private Use Area characters such as UCSUR go under `experimental/`).

## What is generated

`scripts/make_keyman.py` writes these files from `data/layout.json`, `data/words.json` and `fonts/`:

- `source/sp_nasin_luka_pona_ucsur.kmn`: the rules (one character per word, punctuation, delete word, ABC)
- `source/sp_nasin_luka_pona_ucsur.keyman-touch-layout`: the keys and flicks, six layers
  (layer 1; layers 2 and 3 for one word or kept open; ABC)
- `source/sp_nasin_luka_pona_ucsur.css`: the font, embedded, and the small flick labels around each key
- `source/nasin-nanpa-subset.ttf`: the font as TrueType
- `source/welcome.htm`, `source/help/sp_nasin_luka_pona_ucsur.php`: help with the layout tables

The other files (`.kps`, `.kpj`, `README.md`, `HISTORY.md`, `LICENSE.md`, `readme.htm`) are written by hand.
After changing the layout, run the script again and rebuild.
`--latin` makes a version that types toki pona words in Latin letters instead (use another folder for it).

## Build

```sh
pip install fonttools
npm install -g @keymanapp/kmc            # Node.js 20 or later
python3 scripts/make_keyman.py keyman/sp_nasin_luka_pona_ucsur
kmc build keyman/sp_nasin_luka_pona_ucsur
```

The package is `keyman/sp_nasin_luka_pona_ucsur/build/sp_nasin_luka_pona_ucsur.kmp`.
GitHub Actions also builds it on every push (Actions › Keyman build › Artifacts).

## Try it on an iPhone

Install Keyman from the App Store, send the `.kmp` to the phone (AirDrop or Files),
and open it in Keyman with "Install From File". To replace an earlier version, remove it in Keyman first.

## Notes from testing

- Keyman ignores flicks on special (dark) keys that switch layers, so the layer keys are ordinary keys.
- Keyman ignores flicks and long presses on the backspace key, and every layer needs it,
  so "delete word" is the down flick on the space key.
- The iPhone app did not always show the package's font file (tofu), so the font is embedded in the CSS.
- Keyman's layouts allow one hint per key; the four flick labels use CSS on Keyman's key elements,
  sized by each key's height. A future Keyman version could change those elements.
