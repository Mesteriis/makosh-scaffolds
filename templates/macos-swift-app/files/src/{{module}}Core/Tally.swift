/// A count that moves by a step and never goes below zero: the app's logic, free of any UI framework.
public struct Tally: Equatable, Sendable {
    public private(set) var value: Int
    public let step: Int

    /// A tally at `value` (not below zero) that moves by `step` (at least 1).
    public init(value: Int = 0, step: Int = 1) {
        self.value = max(0, value)
        self.step = max(1, step)
    }

    public mutating func increment() {
        value += step
    }

    /// Moves down by the step, stopping at zero.
    public mutating func decrement() {
        value = max(0, value - step)
    }

    public mutating func reset() {
        value = 0
    }

    /// What the window shows: "No items", "1 item" or "<n> items".
    public var label: String {
        switch value {
        case 0: "No items"
        case 1: "1 item"
        default: "\(value) items"
        }
    }
}
