{{^contract}}
/** The backend's health answer, as specs/openapi describes it (tests/unit/health-contract.spec.ts checks that). */
export type Health = {status: "ok" | "degraded"; version: string};
/** The fields of Health, for the contract test. */
export const healthKeys = ["status", "version"] as const satisfies readonly (keyof Health)[];
{{/contract}}
{{#contract}}
/** The backend's health answer: the generated client's type (shared/api/generated, from specs/openapi). */
export type { Health } from "@/shared/api/generated";
{{/contract}}
