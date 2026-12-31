// Draws the keyboard to PNG files in the simulator, without installing it (see .github/workflows/ios.yml).
import UIKit

@main
struct Pictures {
    @MainActor static func main() {
        let out = CommandLine.arguments[1]
        for key in ["spOut", "abcj", "showGlyphs"] { UserDefaults.standard.removeObject(forKey: key) }
        let keyboard = KeyboardViewController()
        let window = UIWindow(frame: CGRect(x: 0, y: 0, width: 390, height: 236))
        keyboard.view.translatesAutoresizingMaskIntoConstraints = true
        window.addSubview(keyboard.view)
        window.isHidden = false

        func keys() -> [FlickKey] {
            keyboard.view.subviews.compactMap { $0 as? FlickKey }
                .sorted { ($0.frame.minY, $0.frame.minX) < ($1.frame.minY, $1.frame.minX) }
        }
        func layout() {
            keyboard.view.frame = window.bounds
            keyboard.view.setNeedsLayout()
            keyboard.view.layoutIfNeeded()
            keys().forEach { $0.setNeedsLayout(); $0.layoutIfNeeded() }
        }
        func picture(_ name: String) {
            layout()
            let format = UIGraphicsImageRendererFormat()
            format.scale = 2
            let png = UIGraphicsImageRenderer(bounds: window.bounds, format: format).pngData { keyboard.view.layer.render(in: $0.cgContext) }
            try! png.write(to: URL(fileURLWithPath: "\(out)/\(name).png"))
            print("picture", name, keys().count, "keys")
        }
        func press(_ key: Int, _ slot: Int = 0) {
            layout()
            keys()[key].onPick?(slot)
        }

        picture("latin1")
        press(0); picture("abc1")
        press(0, 2); picture("abc2")
        press(0); press(0, 2); picture("sp1")
        press(10, 2); picture("sp3")
    }
}
