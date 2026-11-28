<script setup lang="ts">
import { useCounter } from "@/features/counter/model/useCounter";
import { AppButton, AppCard } from "@/shared/ui";

const props = withDefaults(defineProps<{ start?: number }>(), { start: 0 });
const { count, atMin, atMax, increment, decrement } = useCounter(props.start);
</script>

<template>
  <AppCard title="Counter">
    <p
      class="counter__value"
      aria-live="polite"
    >
      {{ count }}
    </p>
    <div class="counter__actions">
      <AppButton
        :disabled="atMin"
        @click="decrement"
      >
        −
      </AppButton>
      <AppButton
        :disabled="atMax"
        @click="increment"
      >
        +
      </AppButton>
    </div>
  </AppCard>
</template>
