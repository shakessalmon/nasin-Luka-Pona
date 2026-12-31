import CoreText
import SwiftUI
import UIKit

/// The container app: how to turn the keyboard on, and a place to try it.
struct ContentView: View {
    @State private var text = ""

    /// The bundled nasin nanpa subset, so that sitelen pona shows here; it has no Latin letters, which use the system font.
    private static let textFont: Font = {
        if let url = Bundle.main.url(forResource: "nasin-nanpa-subset", withExtension: "otf") {
            CTFontManagerRegisterFontsForURL(url as CFURL, .process, nil)
        }
        return .custom("nasin-nanpa", size: 20, relativeTo: .body)
    }()
    private static let version = Bundle.main.infoDictionary?["CFBundleShortVersionString"] as? String ?? "?"

    var body: some View {
        NavigationStack {
            Form {
                Section("Turn on the keyboard") {
                    Text("1. Open Settings › General › Keyboard › Keyboards › Add New Keyboard… and pick ilo Puliku. Full Access is not needed.")
                    Text("2. In any text field, hold \(Image(systemName: "globe")) and choose ilo Puliku.")
                    Button("Open Settings") {
                        if let url = URL(string: UIApplication.openSettingsURLString) {
                            UIApplication.shared.open(url)
                        }
                    }
                }
                Section("Try it") {
                    TextEditor(text: $text)
                        .font(Self.textFont)
                        .frame(minHeight: 120)
                        .autocorrectionDisabled()
                        .textInputAutocapitalization(.never)
                }
                Section("How to type") {
                    Text("Tap a key for the word in the middle, or flick left, up, right or down for the words around it. A space is added after each word.")
                    Text("Most words sit in the direction their glyph points: mi ↓, sina ↑, ona ←, ike ↓, lili ← / suli →.")
                    Text("Left column: ABC letters · layer 2 · layer 3 · \(Image(systemName: "globe")). Flick ABC to type sitelen pona characters (UCSUR) instead of Latin letters; flick it back the same way. Tap \(Image(systemName: "globe")) for the next keyboard; flick it to switch the keys between glyphs and Latin letters.")
                    Text("Tap layer 2 or 3 to type one word from it; flick the key instead to keep the layer open.")
                    Text("In ABC, a letter at the start of a word is capitalized for you, since names are. Tap a/A to switch the case of the last letter. Flick the top left key there for the other layout, ABC DEF as on Japanese phones.")
                    Text("Right column: ⌫ (hold to repeat) · space (← : and ↓ delete a word) · punctuation (tap . ← , ↑ ? ↓ !) · return.")
                    Text("In sitelen pona: space (← [ and ↑ ] start and end a cartouche, for names) · punctuation (tap: middle dot, ← 「, ↑ 」, ↓ colon) · the bottom row of layer 3 has ( ) and { } for long glyphs, ? and !. Other apps need a sitelen pona font to show these characters.")
                    Text("Version \(Self.version)")
                }
            }
            .navigationTitle("ilo Puliku")
        }
    }
}
