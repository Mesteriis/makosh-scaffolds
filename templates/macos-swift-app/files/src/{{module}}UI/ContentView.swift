import SwiftUI
import {{module}}Core

/// The main window's content: the tally's label and the buttons that change it.
public struct ContentView: View {
    @State private var model: TallyModel

    public init(model: TallyModel = TallyModel()) {
        _model = State(initialValue: model)
    }

    public var body: some View {
        VStack(spacing: 16) {
            Text(model.tally.label)
                .font(.title)
                .monospacedDigit()
            HStack {
                Button("Decrease", systemImage: "minus") { model.decrement() }
                    .disabled(model.tally.value == 0)
                Button("Increase", systemImage: "plus") { model.increment() }
                    .keyboardShortcut("+", modifiers: .command)
                Button("Reset") { model.reset() }
            }
        }
        .padding(32)
        .frame(minWidth: 320, minHeight: 180)
    }
}
