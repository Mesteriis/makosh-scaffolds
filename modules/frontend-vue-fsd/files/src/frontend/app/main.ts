import "@/shared/ui/styles/index.css";

import { createApp } from "vue";

import App from "@/app/App.vue";
import { createAppRouter } from "@/app/router";

createApp(App).use(createAppRouter()).mount("#app");
