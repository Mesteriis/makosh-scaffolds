package {{applicationId}}

import {{applicationId}}.domain.Tally
import org.junit.Assert.assertEquals
import org.junit.Test

/** The app module sees the domain module: what the screen shows after three taps on Increase. */
class DomainUseTest {
    @Test
    fun threeIncreasesShowThreeItems() {
        val tally = Tally().increment().increment().increment()
        assertEquals("3 items", tally.label)
    }
}
