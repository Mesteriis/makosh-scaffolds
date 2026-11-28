/** UI without host calls: it shows what it is given. */
export function GreetingView({text}: {text: string | null}) {
  return <main>
    <h1>{{name}}</h1>
    <p role="status">{text ?? "Loading…"}</p>
  </main>;
}
