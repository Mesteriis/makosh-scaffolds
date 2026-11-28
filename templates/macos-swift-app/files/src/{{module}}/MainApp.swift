import AppKit
import SwiftUI
import {{module}}UI

/// Starts the app: one window with ContentView. Started by `swift run`, the process is made a regular app so that its
/// window comes to the front and it shows in the Dock.
@main
struct MainApp: App {
    init() {
        NSApplication.shared.setActivationPolicy(.regular)
    }

    var body: some Scene {
        // Verbatim: a % or a backslash in the title is shown as it is, not read as a format.
        WindowGroup(Text(verbatim: {{title|json}})) {
            ContentView()
        }
    }
}
