import type { Health } from "@/entities/system/model/health";
import { type ApiResult, getJson } from "@/shared/api";

export function getHealth(send?: typeof fetch): Promise<ApiResult<Health>> {
  return getJson<Health>("/api/v1/system/health", send);
}
