import type { Action } from "./actions.ts";

// Keep the menu in sync whenever we register an action.
export const labels = {
  create: "Create",
  archive: "Archive",
} satisfies Record<Action, string>;
