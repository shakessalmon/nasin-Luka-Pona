import UIKit

/// The keyboard's root view. It lets the keys play the system keyboard click
/// (heard when Keyboard Clicks is on in Settings › Sounds & Haptics).
final class KeyboardInputView: UIInputView, UIInputViewAudioFeedback {
    var enableInputClicksWhenVisible: Bool { true }
}

/// The keyboard: a 3×4 flick pad of word keys with a side column on each edge, like the iOS Japanese 12-key pad.
final class KeyboardViewController: UIInputViewController {
    /// sronhatie (Thumb-Key's English layout) with 4-way flicks: the 9 most common letters are taps,
    /// the others are flicks toward the middle key, and h keeps the letters around it.
    private static let abc: [[String]] = [
        ["s", "", "", "w", "j"], ["r", "", "", "", "g"], ["o", "u", "", "", "b"],
        ["n", "", "", "m", ""], ["h", "k", "q", "p", "x"], ["a", "l", "", "", ""],
        ["t", "", "v", "c", ""], ["i", "", "f", "z", ""], ["e", "d", "y", "", ""],
        [KeyboardViewController.shift, "-", "~", "*", "%"], ["'", "\"", "(", ")", ""], ["@", "#", "/", "&", "_"],
    ]
    /// ABC DEF …, as on the Japanese kana keyboard; its last key has the Latin punctuation
    private static let abcj: [[String]] = [
        ["@", "#", "/", "&", "_"], ["a", "b", "c", "", ""], ["d", "e", "f", "", ""],
        ["g", "h", "i", "", ""], ["j", "k", "l", "", ""], ["m", "n", "o", "", ""],
        ["p", "q", "r", "s", ""], ["t", "u", "v", "", ""], ["w", "x", "y", "z", ""],
        [KeyboardViewController.shift, "-", "~", "*", "%"], ["'", "\"", "(", ")", ""], [".", ",", "?", "!", ""],
    ]
    /// Sitelen pona: the empty bottom row of layer 3 has the long glyph and cartouche characters, ? and !
    private static let controlRow: [[String]] = [["(", "", "?", ")", ""], ["{", "", "!", "}", ""], ["[", "", "", "]", ""]]
    /// The ABC slot that switches the case of the last letter
    private static let shift = "a/A"
    /// [tap, ←, ↑, →, ↓]. → is left empty: this key is at the screen edge. The colon is on the space key.
    private static let punctuation = [".", ",", "?", "", "!"]
    private static let punctuationNames = ["Period", "Comma", "Question mark", "", "Exclamation mark"]
    private static let spPunctuation = [TypingRules.dot, "「", "」", "", TypingRules.colon]
    private static let spPunctuationNames = ["Middle dot", "Opening quote", "Closing quote", "", "Colon"]
    private static let layerIcons = ["toki", "soweli", "poki"]
    private static let glyphsDefaultsKey = "showGlyphs"

    private enum Kind { case word, letter }
    /// plain: a side key. soft: a layer open for one word. strong: a layer kept open, or ABC.
    private enum Look { case plain, soft, strong }

    /// 0, 1, 2 = word layers, 3 = ABC
    private var mode = 0
    /// false: layer 2 or 3 goes back to layer 1 after one word. true: it stays open.
    private var layerLocked = false
    private var showGlyphs = UserDefaults.standard.object(forKey: KeyboardViewController.glyphsDefaultsKey) as? Bool ?? true {
        didSet { UserDefaults.standard.set(showGlyphs, forKey: Self.glyphsDefaultsKey) }
    }
    /// What the word keys type: false = Latin letters, true = sitelen pona characters (UCSUR)
    private var spOut = UserDefaults.standard.bool(forKey: "spOut") {
        didSet { UserDefaults.standard.set(spOut, forKey: "spOut") }
    }
    /// The ABC layout: false = sronhatie, true = ABC DEF …
    private var abcj = UserDefaults.standard.bool(forKey: "abcj") {
        didSet { UserDefaults.standard.set(abcj, forKey: "abcj") }
    }
    private var keys: [FlickKey] = []
    private weak var heldKey: FlickKey?
    private let bubble = PreviewBubble()
    private let guide = FlickGuide()
    private weak var guideKey: FlickKey?
    private var heightConstraint: NSLayoutConstraint?
    /// iPhone landscape: a lower keyboard with smaller labels
    private var compact = false

    private var proxy: UITextDocumentProxy { textDocumentProxy }
    private var before: String { proxy.documentContextBeforeInput ?? "" }

    override func loadView() {
        view = KeyboardInputView(frame: .zero, inputViewStyle: .keyboard)
    }

    override func viewDidLoad() {
        super.viewDidLoad()
        view.backgroundColor = Palette.board
        let height = view.heightAnchor.constraint(equalToConstant: 236)
        height.priority = UILayoutPriority(999)
        height.isActive = true
        heightConstraint = height
        view.addSubview(bubble)
        view.addSubview(guide)
        rebuild()
    }

    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        // The system delays touches near the screen edges; keys there should react at once.
        view.window?.gestureRecognizers?.forEach { $0.delaysTouchesBegan = false }
    }

    override func viewWillLayoutSubviews() {
        super.viewWillLayoutSubviews()
        let isCompact = traitCollection.verticalSizeClass == .compact
        guard isCompact != compact else { return }
        compact = isCompact
        heightConstraint?.constant = compact ? 180 : 236
        rebuild()
    }

    override func viewDidLayoutSubviews() {
        super.viewDidLayoutSubviews()
        let pad: CGFloat = 5, gap: CGFloat = 5
        let weights: [CGFloat] = [0.7, 1, 1, 1, 0.7]
        let width = min(view.bounds.width, 520)
        let left = (view.bounds.width - width) / 2 + pad
        let unit = (width - pad * 2 - gap * 4) / weights.reduce(0, +)
        let rowH = (view.bounds.height - pad * 2 - gap * 3) / 4
        for (i, key) in keys.enumerated() {
            let row = i / 5, col = i % 5
            let x = left + weights[..<col].reduce(CGFloat(0)) { $0 + $1 * unit + gap }
            key.frame = CGRect(x: x, y: pad + CGFloat(row) * (rowH + gap), width: weights[col] * unit, height: rowH)
        }
    }

    // MARK: - Building the keys

    /// Font size for the current keyboard height.
    private func size(_ points: CGFloat) -> CGFloat { compact ? points * 0.78 : points }

    private func rebuild() {
        heldKey?.finish(commit: false)
        keys.forEach { $0.removeFromSuperview() }
        var groups: [[String]]
        if mode == 3 {
            groups = abcj ? Self.abcj : Self.abc
        } else {
            groups = KeyboardData.layers.indices.contains(mode) ? KeyboardData.layers[mode].map(\.w) : []
            if mode == 2 && spOut { groups = Array(groups.prefix(9)) + Self.controlRow }
        }
        let left = [mode == 3 ? backKey() : lettersKey(), layerKey(1), layerKey(2), globeKey()]
        let right = [deleteKey(), spaceKey(), punctuationKey(), returnKey()]
        keys = []
        for row in 0..<4 {
            keys.append(left[row])
            for col in 0..<3 {
                let i = row * 3 + col
                keys.append(mainKey(groups.indices.contains(i) ? groups[i] : [], kind: mode < 3 ? .word : .letter))
            }
            keys.append(right[row])
        }
        keys.forEach { view.insertSubview($0, belowSubview: bubble) }
        view.setNeedsLayout()
    }

    private func mainKey(_ words: [String], kind: Kind) -> FlickKey {
        let slots = (0..<5).map { $0 < words.count ? words[$0] : "" }
        let glyphFace = kind == .word && showGlyphs
        let face = { (w: String) in glyphFace ? (KeyboardData.glyphs[w] ?? w) : w }
        let key = FlickKey(color: Palette.key, pressedColor: Palette.pressed)
        key.setLabels(main: face(slots[0]), edges: slots[1...].map(face),
                      size: size(glyphFace ? 24 : kind == .word ? 15 : 18),
                      edgeSize: size(glyphFace ? 12 : kind == .word ? 9 : 11))
        if !slots.contains(where: { !$0.isEmpty }) { key.alpha = 0.35 }
        let name = { (s: String) in s == Self.shift ? "Switch case" : s }
        let pick: (Int) -> Void = { [weak self] i in
            guard let self, !slots[i].isEmpty else { return }
            switch kind {
            case .word:
                if self.spOut {
                    self.proxy.insertText(TypingRules.controls[slots[i]] ?? KeyboardData.glyphs[slots[i]] ?? slots[i])
                } else {
                    self.insertWord(slots[i])
                }
                // layers 2 and 3 are for one word unless they were opened with a flick
                if self.mode != 0 && !self.layerLocked { self.go(0) }
            case .letter:
                if slots[i] == Self.shift {
                    self.toggleCase()
                } else if Self.punctuation.contains(slots[i]) {
                    self.insertPunctuation(slots[i])
                } else {
                    self.insertLetter(slots[i])
                }
            }
        }
        wire(key, guide: true, label: slots[0].isEmpty ? "Empty" : name(slots[0]),
             actions: (1..<5).filter { !slots[$0].isEmpty }.map { ($0, name(slots[$0])) },
             preview: { i in
                 guard !slots[i].isEmpty else { return nil }
                 switch kind {
                 case .word: return (KeyboardData.glyphs[slots[i]], slots[i])
                 case .letter: return (nil, slots[i] == Self.shift ? "Aa" : slots[i])
                 }
             }, pick: pick)
        return key
    }

    /// top: what a flick switches to, drawn small above the face.
    private func sideKey(_ face: String, top: String = "", look: Look = .plain, label: String, actions: [(Int, String)] = [],
                         preview: @escaping (Int) -> (String?, String)?, pick: @escaping (Int) -> Void) -> FlickKey {
        let key: FlickKey
        switch look {
        case .plain: key = FlickKey(color: Palette.side, pressedColor: Palette.key)
        case .soft: key = FlickKey(color: Palette.pressed, pressedColor: Palette.key, textColor: Palette.accent)
        case .strong: key = FlickKey(color: Palette.accent, pressedColor: Palette.pressed, textColor: Palette.onAccent, edgeColor: Palette.onAccent)
        }
        key.setLabels(main: face, edges: ["", top], size: size(TypingRules.isGlyph(face) ? 28 : 15),
                      edgeSize: size(TypingRules.isGlyph(top) ? 13 : 10))
        wire(key, guide: false, label: label, actions: actions, preview: preview, pick: pick)
        return key
    }

    /// A key that only does something on tap.
    private func tapKey(_ face: String, label: String, preview: (String?, String), action: @escaping () -> Void) -> FlickKey {
        sideKey(face, label: label, preview: { $0 == 0 ? preview : nil }, pick: { if $0 == 0 { action() } })
    }

    /// A layer key shows its layer's icon word; while that layer is open it becomes the way back to layer 1.
    /// Tap: open the layer for one word. Flick: keep it open until the key is tapped again.
    private func layerKey(_ n: Int) -> FlickKey {
        let open = mode == n, locked = open && layerLocked
        let word = Self.layerIcons[open ? 0 : n]
        let glyph = showGlyphs ? KeyboardData.glyphs[word] : nil
        return sideKey(glyph ?? word, look: open ? (locked ? .strong : .soft) : .plain,
                       label: open ? "Back to layer 1" : "Layer \(n + 1) for one word",
                       actions: locked ? [] : [(1, "Keep layer \(n + 1) open")],
                       preview: { i in
                           if i == 0 { return (KeyboardData.glyphs[word], word) }
                           if locked { return nil }
                           return (nil, "Keep open")
                       }, pick: { [weak self] i in
                           if i == 0 { self?.go(open ? 0 : n) } else if !locked { self?.go(n, locked: true) }
                       })
    }

    /// On the ABC layer. Tap: back to the words. Flick: the other ABC layout; its first keys show above.
    private func backKey() -> FlickKey {
        let glyph = showGlyphs ? KeyboardData.glyphs["toki"] : nil
        let other = abcj ? "SRO" : "ABC"
        return sideKey(glyph ?? "toki", top: other, look: .strong, label: "Back to layer 1",
                       actions: [(2, "Switch to the \(abcj ? "sronhatie" : "ABC DEF") layout")],
                       preview: { i in i == 0 ? (KeyboardData.glyphs["toki"], "toki") : (nil, other) },
                       pick: { [weak self] i in
                           guard let self else { return }
                           if i == 0 {
                               self.go(0)
                           } else {
                               self.abcj.toggle()
                               self.rebuild()
                           }
                       })
    }

    /// Tap: the letters. Flick: type the other script (Latin letters or sitelen pona); its name shows above.
    private func lettersKey() -> FlickKey {
        let toLatin = spOut
        let other = toLatin ? "lasina" : (KeyboardData.glyphs["sitelen"] ?? "") + (KeyboardData.glyphs["pona"] ?? "")
        return sideKey("ABC", top: other, label: "Letters",
                       actions: [(2, toLatin ? "Type Latin letters" : "Type sitelen pona")],
                       preview: { i in
                           if i == 0 { return (nil, "ABC") }
                           return toLatin ? (nil, other) : (other, "")
                       },
                       pick: { [weak self] i in
                           guard let self else { return }
                           if i == 0 {
                               self.go(3)
                           } else {
                               self.spOut.toggle()
                               self.go(0)
                           }
                       })
    }

    /// Tap: next keyboard. Flick: switch the key faces between glyphs and Latin letters.
    private func globeKey() -> FlickKey {
        let other = showGlyphs ? "Latin" : "Glyphs"
        let key = sideKey("", label: "Next keyboard", actions: [(1, "Show \(other) on the keys")],
                          preview: { i in (nil, i == 0 ? "Next keyboard" : other) },
                          pick: { [weak self] i in
                              guard let self else { return }
                              if i == 0 {
                                  self.advanceToNextInputMode()
                              } else {
                                  self.showGlyphs.toggle()
                                  self.rebuild()
                              }
                          })
        // the system's monochrome globe, not the colored 🌐 emoji
        key.setIcon("globe", pointSize: size(20))
        return key
    }

    /// A flick counts as a tap; deleting a word is the down flick on the space key.
    private func deleteKey() -> FlickKey {
        let key = sideKey("⌫", label: "Delete", preview: { _ in (nil, "1 letter") },
                          pick: { [weak self] _ in self?.proxy.deleteBackward() })
        key.setIcon("delete.left", pointSize: size(18))
        key.onRepeat = { [weak self] in self?.proxy.deleteBackward() }
        return key
    }

    /// Tap: a space. Down: delete a word. Latin: any other flick is a colon (as in "e ni:"); only the left one is drawn
    /// to keep the key quiet. Sitelen pona: a wide space, and left and up start and end a cartouche.
    private func spaceKey() -> FlickKey {
        let key: FlickKey
        if spOut {
            let types = [TypingRules.wideSpace, TypingRules.cartoucheStart, TypingRules.cartoucheEnd, "", ""]
            let faces = ["␣", "[", "]", "", "1 word"]
            key = sideKey("␣", label: "Space", actions: [(1, "Start cartouche"), (2, "End cartouche"), (4, "Delete word")],
                          preview: { i in faces[i].isEmpty ? nil : (nil, faces[i]) },
                          pick: { [weak self] i in
                              if i == 4 { self?.deleteWord() } else if !types[i].isEmpty { self?.proxy.insertText(types[i]) }
                          })
        } else {
            key = sideKey("␣", label: "Space", actions: [(1, "Colon"), (4, "Delete word")],
                          preview: { i in (nil, i == 0 ? "␣" : i == 4 ? "1 word" : ":") },
                          pick: { [weak self] i in
                              if i == 0 {
                                  self?.proxy.insertText(" ")
                              } else if i == 4 {
                                  self?.deleteWord()
                              } else {
                                  self?.insertPunctuation(":")
                              }
                          })
        }
        key.setLabels(main: "␣", edges: spOut ? ["[", "]", "", "⌫"] : [":", "", "", "⌫"], size: size(20), edgeSize: size(13))
        return key
    }

    private func punctuationKey() -> FlickKey {
        let sp = spOut
        let p = sp ? Self.spPunctuation : Self.punctuation
        let names = sp ? Self.spPunctuationNames : Self.punctuationNames
        let key = sideKey(p[0], label: names[0],
                          actions: (1..<5).filter { !p[$0].isEmpty }.map { ($0, names[$0]) },
                          preview: { i in
                              guard !p[i].isEmpty else { return nil }
                              return TypingRules.isGlyph(p[i]) ? (p[i], "") : (nil, p[i])
                          }, pick: { [weak self] i in
                              guard !p[i].isEmpty else { return }
                              if sp { self?.proxy.insertText(p[i]) } else { self?.insertPunctuation(p[i]) }
                          })
        key.setLabels(main: p[0], edges: Array(p[1...]), size: size(20), edgeSize: size(13))
        return key
    }

    private func returnKey() -> FlickKey {
        tapKey("⏎", label: "Return", preview: (nil, "⏎")) { [weak self] in
            self?.trimTrailingSpaces()
            self?.proxy.insertText("\n")
        }
    }

    /// guide: while held, show all five slots as a cross (word and letter keys); otherwise a bubble with the current one.
    /// label and actions are what VoiceOver reads: the tap, and one custom action per flick.
    private func wire(_ key: FlickKey, guide useGuide: Bool, label: String, actions: [(Int, String)],
                      preview: @escaping (Int) -> (String?, String)?, pick: @escaping (Int) -> Void) {
        key.accessibilityLabel = label
        key.accessibilityCustomActions = actions.map { slot, name in
            UIAccessibilityCustomAction(name: name) { _ in
                pick(slot)
                return true
            }
        }
        key.onTouchDown = { [weak self] key in
            UIDevice.current.playInputClick()
            // Touching a new key while another is still held types the held one first.
            if let held = self?.heldKey, held !== key { held.finish(commit: true) }
            self?.heldKey = key
        }
        key.onHover = { [weak self] key, slot in
            guard let self else { return }
            if useGuide {
                if self.guideKey !== key || self.guide.isHidden {
                    self.guideKey = key
                    self.guide.show(around: key.frame, within: self.view.bounds, contents: (0..<5).map(preview))
                    self.view.bringSubviewToFront(self.guide)
                }
                self.guide.highlight(slot)
            } else {
                self.showBubble(over: key, slot: slot, content: preview(slot))
            }
        }
        key.onRelease = { [weak self] key in
            guard let self, self.heldKey === key else { return }
            self.heldKey = nil
            self.bubble.isHidden = true
            self.guide.isHidden = true
        }
        key.onPick = pick
    }

    /// Places the bubble one key away in the flick direction (above the key for a tap), kept inside the keyboard.
    private func showBubble(over key: FlickKey, slot: Int, content: (String?, String)?) {
        let f = key.frame
        let offsets: [CGPoint] = [CGPoint(x: 0, y: -1), CGPoint(x: -1, y: 0), CGPoint(x: 0, y: -1), CGPoint(x: 1, y: 0), CGPoint(x: 0, y: 1)]
        let bubbleSize = CGSize(width: max(f.width, 64), height: max(f.height, 62))
        var origin = CGPoint(x: f.midX + offsets[slot].x * (f.width + 4) - bubbleSize.width / 2,
                             y: f.midY + offsets[slot].y * (f.height + 4) - bubbleSize.height / 2)
        origin.x = min(max(origin.x, 0), view.bounds.width - bubbleSize.width)
        origin.y = min(max(origin.y, 0), view.bounds.height - bubbleSize.height)
        bubble.frame = CGRect(origin: origin, size: bubbleSize)
        bubble.show(glyph: content?.0, text: content?.1 ?? "—")
        view.bringSubviewToFront(bubble)
    }

    private func go(_ newMode: Int, locked: Bool = false) {
        mode = newMode
        layerLocked = locked
        rebuild()
    }

    // MARK: - Editing

    /// Types a word followed by a space, adding a space before it if the text does not end in one.
    private func insertWord(_ word: String) {
        proxy.insertText(TypingRules.word(before, word))
    }

    /// ABC: a letter that starts a word is capitalized, since names in toki pona always are (jan Sonja).
    private func insertLetter(_ s: String) {
        proxy.insertText(TypingRules.letter(before, s))
    }

    /// Punctuation goes right after the last word: drop the auto-inserted space, then add one after the mark.
    private func insertPunctuation(_ mark: String) {
        trimTrailingSpaces()
        proxy.insertText(mark + " ")
    }

    private func trimTrailingSpaces() {
        var text = before
        while text.hasSuffix(" ") {
            proxy.deleteBackward()
            text.removeLast()
        }
    }

    /// Deletes the last word and the spaces after it, or one sitelen pona character.
    private func deleteWord() {
        if let selected = proxy.selectedText, !selected.isEmpty {
            proxy.deleteBackward()
            return
        }
        for _ in 0..<max(TypingRules.wordLength(before), 1) { proxy.deleteBackward() }
    }

    /// Switches the case of the last letter (the a/A key in ABC mode).
    private func toggleCase() {
        guard let last = before.last else { return }
        let s = String(last)
        proxy.deleteBackward()
        proxy.insertText(s == s.lowercased() ? s.uppercased() : s.lowercased())
    }
}
