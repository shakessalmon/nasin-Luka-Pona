# ilo Puliku

*ilo Puliku* — “the flick tool” (called *nasin Luka Pona* until December 2026): a flick keyboard for [toki pona](https://tokipona.org/), modeled on the Japanese 12-key flick pad.
One tap or one flick types one whole word.

![How to use ilo Puliku. Tap a key for the word in the middle, flick left, up, right or down for the words around it. Left column: letters, page 2, page 3, next keyboard. Right column: delete, space, punctuation, new line. Below: the words on pages 1, 2 and 3, and the two layouts of the ABC page.](docs/guide-en.png)

*The picture shows the Keyman version. The web version and the iOS and Android apps type Latin letters only, and there you flick ⌫ to delete a word.*
[The same picture in sitelen pona](docs/guide-sp.png)

- **Tap** a key for the word in the middle; **flick** left, up, right or down for the words around it.
- While you hold a key, its words appear as a cross around it, and the one under your finger is highlighted.
- Related words share a key (pronouns, grammar particles, prepositions, colors, body parts…).
- Where a sitelen pona glyph points somewhere, the word sits in that direction:
  `mi` ↓, `sina` ↑, `ona` ←, `ike` ↓ (`pona` is the tap on that key), `lili` ← / `suli` →, `monsi` ← / `sinpin` →, `anpa` ↓.
- Keys show sitelen pona glyphs; the keyboard types Latin text (`toki `, with the space added for you).

## Install on your phone

ilo Puliku runs in [Keyman](https://keyman.com), a free keyboard app.

1. Install Keyman: [**iPhone and iPad** (App Store)](https://apps.apple.com/us/app/keyman/id933676545) · [**Android** (Google Play)](https://play.google.com/store/apps/details?id=com.tavultesoft.kmapro)
2. On the phone, download the keyboard: [**ilo_puliku.kmp**](https://github.com/shakessalmon/nasin-Luka-Pona/releases/latest/download/ilo_puliku.kmp)
3. Install it in Keyman:
   - **iPhone, iPad:** open the downloaded file with Keyman, or in Keyman choose Settings › Install From File.
   - **Android:** in Keyman, choose Settings › Install Keyboard or Dictionary › Install from local file, and pick the file in Downloads.
4. To use it in other apps:
   - **iPhone, iPad:** Settings › General › Keyboard › Keyboards › Add New Keyboard… › Keyman, then turn on Allow Full Access ([Keyman needs it](https://help.keyman.com/products/iphone-and-ipad/current-version/start/installing-system-keyboard) on iOS 16 and later).
   - **Android:** turn on Keyman in the phone's keyboard settings and choose it as the keyboard.

There is also an early [Android app](#android-keyboard) that works without Keyman. The [iPhone app](#ios-keyboard) has to be built with Xcode for now.

**Or try it in the browser first:** open `web/index.html` on a phone, or the GitHub Pages site: https://shakessalmon.github.io/nasin-Luka-Pona/web/. The page is in toki pona; tap "English" at the top for English.

## Layers

| Layer | Contents | Words |
|---|---|---|
| 1 | The most frequent words — about 87% of real toki pona text | 57 |
| 2 | Animals, plants, sky, matter, colors, body, people, feelings, senses | 49 |
| 3 | Position, boxes & opening/closing, conflict, objects, shapes, trade, middle & mirror, words about toki pona | 31 |

All 131 *core* and *common* words from lipu Linku are included, plus the other six words of ku suli: epiku, jasima, kokosila, lanpan, meso and oko. Empty slots are left for nimisin or personal picks.
The full layout is in [`data/layout.json`](data/layout.json): each key lists `[tap, left, up, right, down]`.

Side columns (like the iOS Japanese keyboard):

- Left: ABC (letters for names, in the sronhatie layout from [Thumb-Key](https://github.com/dessalines/thumb-key); the first letter of a word is capitalized for you) · layer 2 · layer 3 (tap = one word, flick = keep the layer open) · next keyboard
- Right: ⌫ (tap = one letter, hold = keep deleting, flick = one word) · space (flick = `:`) · punctuation (tap `.`, ← `,`, ↑ `?`, ↓ `!`) · return

## iOS keyboard

`ios/NasinLukaPona.xcodeproj` builds a small app and the keyboard extension inside it.
The keyboard reads `data/layout.json` and `data/words.json` and uses `fonts/nasin-nanpa-subset.otf` for the glyphs, so it always matches the data files.
It does not need Full Access.

On the keyboard, tap the globe key for the next keyboard, or flick it to switch the keys between glyphs and Latin letters.
Hold ⌫ to keep deleting letters. Keys click when Keyboard Clicks is on in Settings › Sounds & Haptics, and VoiceOver reads each key, with its flicks as actions.

### Install on your iPhone with a free Apple ID

1. Open `ios/NasinLukaPona.xcodeproj` in Xcode.
2. Xcode › Settings › Accounts: add your Apple ID.
3. Select the project, then for **both** targets (NasinLukaPona and NasinLukaPonaKeyboard) open Signing & Capabilities and set Team to your Personal Team.
   If Xcode says the bundle identifier is not available, change `com.shakessalmon.nasinlukapona` to your own in both targets (the keyboard's must start with the app's, followed by `.keyboard`).
4. Connect the iPhone with a cable. On the iPhone, turn on Settings › Privacy & Security › Developer Mode (it appears after the iPhone has been connected to Xcode once) and restart.
5. Choose the iPhone as the run destination and press Run.
6. The first time, trust your certificate on the iPhone: Settings › General › VPN & Device Management.
7. Settings › General › Keyboard › Keyboards › Add New Keyboard… › ilo Puliku.

With a free Apple ID the app stops working after 7 days. Press Run in Xcode again to reinstall it.

## Keyman keyboard

`keyman/` has ilo Puliku as a [Keyman](https://keyman.com) keyboard, for the free Keyman apps on iPhone, iPad and Android.
Like the app, it shows sitelen pona glyphs on the keys and types Latin letters;
flick its ABC key to type sitelen pona (UCSUR) with cartouches and long glyphs. See [keyman/README.md](keyman/README.md).

## Android keyboard

`android/` is an Android Studio project with the same keyboard (Android 9 or later).
It reads the same `data/` files and font, and it has no internet permission.
Unlike iOS, it can be installed without a store or a developer account:

1. On the phone, download [**ilo-puliku.apk**](https://github.com/shakessalmon/nasin-Luka-Pona/releases/latest/download/ilo-puliku.apk).
2. Open it. Allow your browser or file app to install unknown apps when asked.
3. Open the app, tap **Open keyboard settings**, turn on ilo Puliku, then **Choose keyboard**.

It is a first version and has had little testing on real phones.
The debug build is signed with the fixed key in `android/app/debug.keystore`, so a newer build installs over an older one.
TalkBack support (reading the keys aloud) is not done yet.

## Roadmap

- [x] Word list and frequency ranking
- [x] Web prototype
- [x] iOS keyboard extension (Swift) — first version, needs testing on a device
- [x] Android keyboard (Kotlin) — first version, needs testing on a device
- [x] Keyman keyboard — tested in the Keyman iPhone app
- [ ] Optional output of sitelen pona (UCSUR) instead of Latin text (done in the Keyman keyboard)

## Repository layout

```
web/index.html            web prototype (single file, font embedded)
data/words.json           137 words: frequency rank (none yet for the six added ku suli words), Linku category, UCSUR codepoint, English/Japanese glosses
data/layout.json          the three layers
fonts/                    subset of the nasin nanpa font (.woff2 for the web, .otf for iOS), its UCSUR version (Keyman) + its license
ios/                      Xcode project: container app (App/) and keyboard extension (Keyboard/)
android/                  Android Studio project: setup screen and keyboard service (app/src/main/java/…)
keyman/                   Keyman keyboard project (generated by scripts/make_keyman.py)
scripts/                  scripts used to build words.json, layout.json, the font subsets and the icon (the nasin glyph)
```

## Credits and licenses

- Made by jan Sake ([shakessalmon](https://github.com/shakessalmon)) and ilo Claude.
- Code: MIT License (see `LICENSE`).
- Word data, categories, glosses and glyph codepoints: [lipu Linku / sona](https://github.com/lipu-linku/sona), CC BY-SA 4.0. `data/words.json` is a derivative and is shared under CC BY-SA 4.0.
- Word frequency: [sona pona wiki – Word frequency](https://sona.pona.la/wiki/Word_frequency) (ilo Muni counts, September 2024).
- Font: [nasin nanpa](https://github.com/ETBCOR/nasin-nanpa) by jan Itan, MIT License (`fonts/LICENSE-nasin-nanpa.txt`).
