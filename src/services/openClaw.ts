import type { ServiceHealth, ServiceHealthCheck } from "./types";

export const getOpenClawHealth: ServiceHealthCheck = (): ServiceHealth => ({
  id: "openclaw",
  label: "OpenClaw",
  status: "not_configured",
  detail: "Remote control connector not configured",
});
