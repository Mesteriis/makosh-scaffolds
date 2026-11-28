/** What the API's health answer means; anything unexpected counts as unreachable. */
export type Health = {status: "ok"} | {status: "unreachable"; detail: string};

export function readHealth(body: unknown): Health {
  if (typeof body === "object" && body !== null && "status" in body && body.status === "ok") return {status: "ok"};
  return {status: "unreachable", detail: "unexpected answer"};
}
