import { computed, ref } from "vue";

import { clamp } from "@/shared/lib";

/** A count kept between a lower and an upper bound: the flow behind CounterCard, to be replaced by a real one. */
export function useCounter(start = 0, {min = 0, max = 10} = {}) {
  const count = ref(clamp(start, min, max));
  const atMin = computed(() => count.value <= min);
  const atMax = computed(() => count.value >= max);
  const increment = () => { count.value = clamp(count.value + 1, min, max); };
  const decrement = () => { count.value = clamp(count.value - 1, min, max); };
  return {count, atMin, atMax, increment, decrement};
}
