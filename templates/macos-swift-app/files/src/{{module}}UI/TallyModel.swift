import Observation
import {{module}}Core

/// The state a view watches: it holds a Tally and passes the view's actions to it.
@MainActor
@Observable
public final class TallyModel {
    public private(set) var tally: Tally

    public init(tally: Tally = Tally()) {
        self.tally = tally
    }

    public func increment() { tally.increment() }
    public func decrement() { tally.decrement() }
    public func reset() { tally.reset() }
}
