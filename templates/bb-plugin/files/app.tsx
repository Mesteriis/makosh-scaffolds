import { definePluginApp, useRpc } from "@get-bb/plugin-sdk/app";
import { useEffect, useState } from "react";
import type { rpc } from "./src/adapters/bb/rpc.ts";
import { GreetingView } from "./src/ui/greeting-view.tsx";

function Page() {
  const client = useRpc<typeof rpc>();
  const [text, setText] = useState<string | null>(null);
  useEffect(() => {
    let live = true;
    client.call("greet", {name: "BB"}).then(result => { if (live) setText(result.text); }, () => { if (live) setText("The server did not answer."); });
    return () => { live = false; };
  }, [client]);
  return <GreetingView text={text}/>;
}

export default definePluginApp(app => {
  app.slots.navPanel({id: "main", title: {{displayName|json}}, icon: "Puzzle", path: "main", component: Page});
});
