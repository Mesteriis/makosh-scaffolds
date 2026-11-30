export { getHealth } from "@/entities/system/api/get-health";
{{^contract}}
export { type Health, healthKeys } from "@/entities/system/model/health";
{{/contract}}
{{#contract}}
export type { Health } from "@/entities/system/model/health";
{{/contract}}
