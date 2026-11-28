import { experimental_defineHostEntry } from "@get-bb/plugin-sdk/host";
import { hostname } from "node:os";
import { hostContract } from "./src/adapters/bb/host-contract.ts";

/** Runs on each machine BB reaches; the server calls it through bb.hosts. */
export default experimental_defineHostEntry({
  contract: hostContract,
  handlers: {
    machine: () => ({name: hostname()}),
  },
});
