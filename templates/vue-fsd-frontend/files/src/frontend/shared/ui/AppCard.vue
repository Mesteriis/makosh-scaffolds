<script setup lang="ts">
defineProps<{ title: string }>();
</script>

<template>
  <section class="app-card">
    <h2 class="app-card__title">
      {{ title }}
    </h2>
    <slot />
  </section>
</template>
