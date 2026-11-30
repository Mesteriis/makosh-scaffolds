{{^contract}}
export { type ApiResult, getJson } from "@/shared/api/http";
{{/contract}}
{{#contract}}
export { type ApiResult, settled } from "@/shared/api/http";
{{/contract}}
