package {{applicationId}}.domain

/** A count that moves by a step and never goes below zero: the app's logic, free of Android. */
data class Tally(val value: Int = 0, val step: Int = 1) {
    init {
        require(step >= 1) { "step must be at least 1, was $step" }
        require(value >= 0) { "value must not be negative, was $value" }
    }

    fun increment(): Tally = copy(value = value + step)

    /** Moves down by the step, stopping at zero. */
    fun decrement(): Tally = copy(value = maxOf(0, value - step))

    fun reset(): Tally = copy(value = 0)

    /** What the screen shows: "No items", "1 item" or "<n> items". */
    val label: String
        get() = when (value) {
            0 -> "No items"
            1 -> "1 item"
            else -> "$value items"
        }
}
