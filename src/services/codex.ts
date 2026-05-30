import type { ServiceHealth, ServiceHealthCheck } from "./types";

export const getCodexHealth: ServiceHealthCheck = (): ServiceHealth => ({
  id: "codex",
  label: "Codex",
  status: "not_configured",
  detail: "Codex CLI bridge not configured",
});
