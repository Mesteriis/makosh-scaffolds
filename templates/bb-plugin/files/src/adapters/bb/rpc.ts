import { defineRpcContract } from "@get-bb/plugin-sdk";
import { z } from "zod";

/** What the app asks of the server. */
export const rpc = defineRpcContract({
  greet: {input: z.object({name: z.string().max(80)}), output: z.object({text: z.string()})},
});
