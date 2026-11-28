<script setup lang="ts">
import { CounterCard } from "@/features/counter";
import { appConfig } from "@/shared/config";
import { AppCard } from "@/shared/ui";
</script>

<template>
  <section class="page">
    <h1>{{ appConfig.title }}</h1>
    <AppCard title="The layers">
      <p>
        Pages compose features, features hold the flows a user goes through, and shared holds what any layer may use.
        A layer imports only the layers below it; ESLint checks it.
      </p>
    </AppCard>
    <CounterCard :start="0" />
  </section>
</template>
