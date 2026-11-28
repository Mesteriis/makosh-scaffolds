import { createRouter, createWebHistory, type Router, type RouteRecordRaw, type RouterHistory } from "vue-router";

export const routes: RouteRecordRaw[] = [
  {path: "/", name: "home", component: () => import("@/pages/home")},
  {path: "/:pathMatch(.*)*", name: "not-found", component: () => import("@/pages/not-found")},
];

/** The app's router; tests pass a memory history. */
export function createAppRouter(history: RouterHistory = createWebHistory(import.meta.env.BASE_URL)): Router {
  return createRouter({history, routes, scrollBehavior: () => ({top: 0})});
}
