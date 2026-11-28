import { readFileSync } from "node:fs";
import { resolve } from "node:path";

import { describe, expect, it } from "vitest";

import { healthKeys } from "@/entities/system";

// The contract the backend serves (specs/openapi, kept equal to the backend by its own test) and the type the app reads.
// Vitest runs in src/frontend/, two levels below the repository root.
const spec = JSON.parse(readFileSync(resolve(process.cwd(), "../../specs/openapi/{{name}}.openapi.json"), "utf8"));

describe("the health contract", () => {
  it("has the path the app calls, and the fields its type names", () => {
    const answer = spec.paths["/api/v1/system/health"].get.responses["200"].content["application/json"].schema;
    const schema = spec.components.schemas[answer.$ref.split("/").at(-1)];
    expect(Object.keys(schema.properties).sort()).toEqual([...healthKeys].sort());
    expect(schema.properties.status.enum).toEqual(["ok", "degraded"]);
  });
});
