/** What count_words answers: the server's logic, free of the MCP SDK and of Node.js, so it is tested by itself. */
export type WordCount = {words: number; characters: number; lines: number};

/** Words are runs of letters, digits, apostrophes and hyphens in any script; characters are code points. */
export function countWords(text: string): WordCount {
  const words = text.match(/[\p{L}\p{N}'’-]+/gu)?.length ?? 0;
  const characters = [...text].length;
  const lines = text === "" ? 0 : text.split(/\r\n|\r|\n/).length;
  return {words, characters, lines};
}
