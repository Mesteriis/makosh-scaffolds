import type { BbPluginApi } from "@get-bb/plugin-sdk";
import { rpc } from "./src/adapters/bb/rpc.ts";
import { greeting } from "./src/core/greeting.ts";

export default function plugin(bb: BbPluginApi): void {
  bb.rpc.register(rpc, {
    greet: ({name}) => ({text: greeting(name)}),
  });
}
