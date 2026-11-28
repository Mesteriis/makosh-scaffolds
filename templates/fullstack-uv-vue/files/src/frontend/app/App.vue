<script setup lang="ts">
import { RouterView } from "vue-router";

import { appConfig } from "@/shared/config";
</script>

<template>
  <div class="app">
    <header class="app__header">
      <strong>{{ appConfig.title }}</strong>
    </header>
    <main class="app__main">
      <RouterView />
    </main>
  </div>
</template>
