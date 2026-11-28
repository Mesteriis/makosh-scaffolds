package {{applicationId}}.domain

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test

class TallyTest {
    @Test
    fun movesByItsStep() {
        val tally = Tally(step = 5).increment().increment()
        assertEquals(10, tally.value)
        assertEquals(5, tally.decrement().value)
    }

    @Test
    fun neverGoesBelowZero() {
        val tally = Tally(value = 3, step = 5).decrement()
        assertEquals(0, tally.value)
        assertEquals(0, tally.decrement().value)
    }

    @Test
    fun refusesAStepBelowOneAndANegativeValue() {
        assertThrows(IllegalArgumentException::class.java) { Tally(step = 0) }
        assertThrows(IllegalArgumentException::class.java) { Tally(value = -1) }
    }

    @Test
    fun resetGoesBackToZero() {
        assertEquals(Tally(step = 2), Tally(value = 7, step = 2).reset())
    }

    @Test
    fun labelSaysHowMany() {
        assertEquals("No items", Tally(0).label)
        assertEquals("1 item", Tally(1).label)
        assertEquals("2 items", Tally(2).label)
        assertEquals("12 items", Tally(12).label)
    }
}
