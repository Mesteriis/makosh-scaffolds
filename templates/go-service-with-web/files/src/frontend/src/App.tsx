import { useEffect, useState } from "react";
import { readHealth, type Health } from "./health.ts";

export function App() {
  const [health, setHealth] = useState<Health | null>(null);
  useEffect(() => {
    const controller = new AbortController();
    fetch("/api/health", {signal: controller.signal})
      .then(async response => { setHealth(readHealth(await response.json())); })
      .catch((error: unknown) => { if (!controller.signal.aborted) setHealth({status: "unreachable", detail: String(error)}); });
    return () => { controller.abort(); };
  }, []);
  return <main>
    <h1>{{name}}</h1>
    <p role="status">{health === null ? "Checking the API…" : health.status === "ok" ? "The API is up." : "The API is unreachable."}</p>
  </main>;
}
