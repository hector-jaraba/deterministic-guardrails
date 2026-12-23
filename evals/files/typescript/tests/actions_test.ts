import { handlers } from "../src/actions.ts";

Deno.test("creates a resource", () => {
  if (handlers.create() !== 201) throw new Error("expected 201");
});
