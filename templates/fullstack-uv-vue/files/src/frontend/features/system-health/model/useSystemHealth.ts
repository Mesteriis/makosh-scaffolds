import { ref } from "vue";

import { getHealth, type Health } from "@/entities/system";

/** The backend's health, read on demand: what SystemHealthCard shows. */
export function useSystemHealth(send?: typeof fetch) {
  const health = ref<Health | null>(null);
  const error = ref<string | null>(null);
  const loading = ref(false);
  async function load() {
    loading.value = true;
    const result = await getHealth(send);
    loading.value = false;
    health.value = result.ok ? result.data : null;
    error.value = result.ok ? null : result.error;
  }
  return {health, error, loading, load};
}
