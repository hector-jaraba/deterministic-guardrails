export type Action = "create" | "archive";

export const handlers = {
  create: () => 201,
  archive: () => 204,
} satisfies Record<Action, () => number>;
