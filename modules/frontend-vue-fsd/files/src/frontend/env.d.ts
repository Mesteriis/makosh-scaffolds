/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** The title the app shows; set in the repository's root environment file. */
  readonly VITE_APP_TITLE?: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
