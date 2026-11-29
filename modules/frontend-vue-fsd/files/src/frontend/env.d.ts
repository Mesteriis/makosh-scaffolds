/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** The title the app shows; set in the repository's root environment file. */
  readonly VITE_APP_TITLE?: string;
{{#telemetry}}
  /** The OTLP/HTTP collector the browser's spans go to; none when empty. */
  readonly VITE_OTEL_ENDPOINT?: string;
{{#sentry}}
  /** Sentry's DSN for the browser, public once built; no Sentry when empty. */
  readonly VITE_SENTRY_DSN?: string;
{{/sentry}}
{{/telemetry}}
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
