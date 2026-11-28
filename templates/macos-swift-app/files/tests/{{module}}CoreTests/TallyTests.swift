import Testing
import {{module}}Core

@Suite struct TallyTests {
    @Test func movesByItsStep() {
        var tally = Tally(step: 5)
        tally.increment()
        tally.increment()
        #expect(tally.value == 10)
        tally.decrement()
        #expect(tally.value == 5)
    }

    @Test func neverGoesBelowZero() {
        var tally = Tally(value: 3, step: 5)
        tally.decrement()
        #expect(tally.value == 0)
        tally.decrement()
        #expect(tally.value == 0)
        #expect(Tally(value: -4).value == 0)
    }

    @Test func aStepIsAtLeastOne() {
        #expect(Tally(step: 0).step == 1)
        #expect(Tally(step: -3).step == 1)
    }

    @Test func resetGoesBackToZero() {
        var tally = Tally(value: 7)
        tally.reset()
        #expect(tally == Tally())
    }

    @Test(arguments: [(0, "No items"), (1, "1 item"), (2, "2 items"), (12, "12 items")])
    func labelSaysHowMany(value: Int, label: String) {
        #expect(Tally(value: value).label == label)
    }
}
