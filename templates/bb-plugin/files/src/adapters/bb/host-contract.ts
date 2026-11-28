import { defineRpcContract } from "@get-bb/plugin-sdk";
import { z } from "zod";

/** What the server asks of a machine. */
export const hostContract = defineRpcContract({
  machine: {input: z.object({}), output: z.object({name: z.string()})},
});
