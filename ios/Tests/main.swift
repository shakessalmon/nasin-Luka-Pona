// Run on a Mac: swiftc ios/Keyboard/TypingRules.swift ios/Tests/main.swift -o /tmp/rules && /tmp/rules
import Foundation

var failures = 0
func check(_ name: String, _ got: String, _ want: String) {
    if got != want { failures += 1 }
    print(got == want ? "ok  " : "FAIL", name, got == want ? "" : "got \(got.debugDescription), want \(want.debugDescription)")
}
func afterDelete(_ s: String) -> String { String(s.dropLast(TypingRules.wordLength(s))) }
let toki = "\u{F196C}"

check("Latin word", afterDelete("mi toki pona "), "mi toki ")
check("word and mark", afterDelete("mi toki: "), "mi ")
check("only word", afterDelete("mi"), "")
check("empty", afterDelete(""), "")
check("glyph", afterDelete(toki + toki), toki)
check("wide space", afterDelete(toki + TypingRules.wideSpace), toki)
check("cartouche", afterDelete(toki + TypingRules.cartoucheStart), toki)
check("quote", afterDelete(toki + "「"), toki)
check("Latin after glyph", afterDelete(toki + "Sonja "), toki)
check("name", TypingRules.letter("jan ", "s"), "S")
check("inside a name", TypingRules.letter("jan S", "o"), "o")
check("symbol", TypingRules.letter("", "@"), "@")
check("word after space", TypingRules.word("mi ", "toki"), "toki ")
check("word after letter", TypingRules.word("mi", "toki"), " toki ")
exit(failures == 0 ? 0 : 1)
