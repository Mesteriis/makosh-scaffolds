<script setup lang="ts">
import { SystemHealthCard } from "@/features/system-health";
import { appConfig } from "@/shared/config";
import { AppCard } from "@/shared/ui";
</script>

<template>
  <section class="page">
    <h1>{{ appConfig.title }}</h1>
    <AppCard title="The layers">
      <p>
        Pages compose features, features hold the flows a user goes through, entities what the app is about, and shared
        what any layer may use. A layer imports only the layers below it; ESLint checks it.
      </p>
    </AppCard>
    <SystemHealthCard />
  </section>
</template>
