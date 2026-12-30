export const documentQueryKeys = {
  availability: (id: string) => ["documents", id, "availability"] as const,
  lists: (id: string) => ["documents", id, "list"] as const,
  list: (id: string, cursor: string | null) => ["documents", id, "list", cursor] as const,
  settings: (id: string) => ["documents", id, "settings"] as const,
  weekly: (id: string) => ["documents", id, "weekly"] as const,
  history: (id: string, document: string) => ["documents", id, "history", document] as const,
  precision: () => ["admin", "documents", "precision"] as const,
  months: (id: string) => ["documents", id, "month"] as const,
  month: (id: string, month: string) => ["documents", id, "month", month] as const,
};
