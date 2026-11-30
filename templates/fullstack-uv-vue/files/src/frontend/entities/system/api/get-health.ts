{{^contract}}
import type { Health } from "@/entities/system/model/health";
import { type ApiResult, getJson } from "@/shared/api";

export function getHealth(send?: typeof fetch): Promise<ApiResult<Health>> {
  return getJson<Health>("/api/v1/system/health", send);
}
{{/contract}}
{{#contract}}
import type { Health } from "@/entities/system/model/health";
import { type ApiResult, settled } from "@/shared/api";
import { health } from "@/shared/api/generated";

export function getHealth(send?: typeof fetch): Promise<ApiResult<Health>> {
  return settled(health(send ? {fetch: send} : {}), "/api/v1/system/health");
}
{{/contract}}
