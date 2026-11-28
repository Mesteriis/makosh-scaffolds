<script setup lang="ts">
import { onMounted } from "vue";

import { useSystemHealth } from "@/features/system-health/model/useSystemHealth";
import { AppButton, AppCard } from "@/shared/ui";

const props = defineProps<{ send?: typeof fetch }>();
const { health, error, loading, load } = useSystemHealth(props.send);
onMounted(load);
</script>

<template>
  <AppCard title="Backend">
    <p
      v-if="loading"
      role="status"
    >
      Asking the API…
    </p>
    <p
      v-else-if="error"
      role="alert"
    >
      {{ error }}
    </p>
    <p
      v-else-if="health"
      class="health"
    >
      {{ health.status }} · version {{ health.version }}
    </p>
    <AppButton
      :disabled="loading"
      @click="load"
    >
      Check again
    </AppButton>
  </AppCard>
</template>
