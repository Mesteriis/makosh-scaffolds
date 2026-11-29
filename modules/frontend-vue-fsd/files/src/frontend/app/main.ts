import "@/shared/ui/styles/index.css";

import { createApp } from "vue";

import App from "@/app/App.vue";
import { createAppRouter } from "@/app/router";
{{#telemetry}}
import { startTelemetry } from "@/shared/observability";
{{/telemetry}}

{{^telemetry}}
createApp(App).use(createAppRouter()).mount("#app");
{{/telemetry}}
{{#telemetry}}
{{^sentry}}
startTelemetry();
createApp(App).use(createAppRouter()).mount("#app");
{{/sentry}}
{{#sentry}}
// Mounted once Sentry has started (at once without a DSN), so that it sees the first mount's errors too.
const app = createApp(App).use(createAppRouter());
void startTelemetry(app).finally(() => app.mount("#app"));
{{/sentry}}
{{/telemetry}}
