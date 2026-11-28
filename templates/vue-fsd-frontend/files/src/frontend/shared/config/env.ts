/** The app's settings, read once from Vite's environment (VITE_* keys of the root environment file). */
export const appConfig = {
  title: import.meta.env.VITE_APP_TITLE?.trim() || {{name|json}},
} as const;
