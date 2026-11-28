/** The plugin's own logic stays here, free of BB and Node.js, so it is tested on its own. */
export function greeting(name: string): string {
  const trimmed = name.trim();
  return trimmed ? "Hello, " + trimmed + "!" : "Hello!";
}
