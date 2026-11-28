<script setup lang="ts">
withDefaults(defineProps<{ disabled?: boolean; type?: "button" | "submit" }>(), { disabled: false, type: "button" });
const emit = defineEmits<{ click: [event: MouseEvent] }>();
</script>

<template>
  <button
    class="app-button"
    :type="type"
    :disabled="disabled"
    @click="emit('click', $event)"
  >
    <slot />
  </button>
</template>
