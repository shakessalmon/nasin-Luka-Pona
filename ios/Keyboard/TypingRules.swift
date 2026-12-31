/// The sitelen pona control characters and punctuation (UCSUR), and the rules that need no UIKit
/// (checked by ios/Tests/main.swift).
enum TypingRules {
    static let cartoucheStart = "\u{F1990}"
    static let cartoucheEnd = "\u{F1991}"
    static let dot = "\u{F199C}"
    static let colon = "\u{F199D}"
    static let wideSpace = "\u{3000}"

    /// What the bottom row of layer 3 types in sitelen pona; the glyph between ( ) or { } is drawn long.
    static let controls = [
        "(": "\u{F1997}", ")": "\u{F1998}", "{": "\u{F199A}", "}": "\u{F199B}",
        "[": cartoucheStart, "]": cartoucheEnd,
    ]

    private static func isGlyph(_ c: Character) -> Bool {
        c.unicodeScalars.first.map { (0xF1900...0xF19FF).contains($0.value) } ?? false
    }

    /// The text starts with a sitelen pona character, so it is drawn with the glyph font.
    static func isGlyph(_ s: String) -> Bool { s.first.map { isGlyph($0) } ?? false }

    private static func standsAlone(_ c: Character) -> Bool { isGlyph(c) || c == "\u{3000}" || c == "「" || c == "」" }

    /// How many characters "delete a word" removes from the end of `before`: one sitelen pona character or wide space,
    /// or a Latin word with the punctuation and spaces after it. 0 if there is nothing to delete.
    static func wordLength(_ before: String) -> Int {
        guard let last = before.last else { return 0 }
        if standsAlone(last) { return 1 }
        var text = Substring(before)
        while let c = text.last, c.isWhitespace, c != "\u{3000}" { text.removeLast() }
        while let c = text.last, !c.isWhitespace, !standsAlone(c) { text.removeLast() }
        return before.count - text.count
    }

    /// ABC: a letter that starts a word is capitalized, since names in toki pona always are (jan Sonja).
    static func letter(_ before: String, _ s: String) -> String {
        let startsWord = before.last.map { $0.isWhitespace } ?? true
        let isLetter = s.count == 1 && s.first?.isLowercase == true
        return startsWord && isLetter ? s.uppercased() : s
    }

    /// A Latin word with a space after it, and one before it if the text does not end in one.
    static func word(_ before: String, _ word: String) -> String {
        let needsSpace = before.last.map { !$0.isWhitespace } ?? false
        return (needsSpace ? " " : "") + word + " "
    }
}
