# Keyman keyboard

`nasin_luka_pona/` is nasin Luka Pona as a [Keyman](https://keyman.com) keyboard project.
Like the app, its keys show sitelen pona glyphs and it types toki pona words in Latin letters,
with the space added for you. Flick the ABC key to type sitelen pona characters (UCSUR) instead,
with cartouches and long glyphs. It runs in the Keyman apps for iPhone, iPad and Android and in Keyman for the web,
and needs Keyman 17 or later (flick gestures).

The folder follows the layout of the [keymanapp/keyboards](https://github.com/keymanapp/keyboards) repository.
The text it types is plain Unicode, so it could go under `release/n/nasin_luka_pona/`; whether key labels in the
Private Use Area (the UCSUR glyphs) are accepted there is to be asked. Otherwise it goes under `experimental/n/`.

## What is generated

`scripts/make_keyman.py` writes these files from `data/layout.json`, `data/words.json` and `fonts/`:

- `source/nasin_luka_pona.kmn`: the rules (words with their spaces, punctuation, delete word, ABC)
- `source/nasin_luka_pona.keyman-touch-layout`: the keys and flicks, seven layers for each output
  (layer 1; layers 2 and 3 for one word or kept open; ABC in two layouts), named `default`, `l2`, ... and `s_default`, `s_l2`, ...
- `source/nasin_luka_pona.css`: the small flick labels around each key
- `source/nasin-nanpa-UCSUR.ttf`: the package's font (OSK and display font), from `fonts/nasin-nanpa-4.0.2-UCSUR.otf`.
  The keyboards repository asks for one font file (two files both named "nasin-nanpa" inside cannot be installed
  together on Windows) and no font embedded in the CSS or the help page.
- `source/welcome.htm`, `source/help/nasin_luka_pona.php`: help with the layout tables

The other files (`.kps`, `.kpj`, `README.md`, `HISTORY.md`, `LICENSE.md`, `readme.htm`) are written by hand.
After changing the layout, run the script again and rebuild.
Keyman needs the globe key (`K_LOPT`) on every layer, so the output switch is on the ABC key's flicks
and the ABC layout switch (sronhatie, or ABC DEF ... as on the Japanese kana keyboard) on the back key's flicks.

## Build

```sh
pip install fonttools
npm install -g @keymanapp/kmc            # Node.js 20 or later
python3 scripts/make_keyman.py keyman/nasin_luka_pona
kmc build keyman/nasin_luka_pona
```

The package is `keyman/nasin_luka_pona/build/nasin_luka_pona.kmp`.
GitHub Actions also builds it on every push (Actions › Keyman build › Artifacts).

## Try it on an iPhone

Install Keyman from the App Store, send the `.kmp` to the phone (AirDrop or Files),
and open it in Keyman with "Install From File". To replace an earlier version, remove it in Keyman first.

## Notes from testing

- Keyman ignores flicks on special (dark) keys that switch layers, so the layer keys are ordinary keys.
- Keyman ignores flicks and long presses on the backspace key, and every layer needs it,
  so "delete word" is the down flick on the space key.
- Each Keyman app loads the package's font under its own family name (`nasin_luka_pona__osk` on iOS,
  `nasin-nanpa-UCSUR` on Android, `nasin-nanpa` on the web); the CSS for the flick labels names all three.
- Do not name a font on a key or in the touch layout: the app has not loaded a font by that name, and the key shows tofu.
- Keyman's layouts allow one hint per key; the four flick labels use CSS on Keyman's key elements,
  sized by each key's height. A future Keyman version could change those elements.
