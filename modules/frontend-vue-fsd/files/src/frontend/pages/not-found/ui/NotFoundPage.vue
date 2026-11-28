<script setup lang="ts">
import { RouterLink } from "vue-router";

import { AppCard } from "@/shared/ui";
</script>

<template>
  <section class="page">
    <AppCard title="Page not found">
      <p>There is no page at this address.</p>
      <RouterLink :to="{ name: 'home' }">
        Back home
      </RouterLink>
    </AppCard>
  </section>
</template>
