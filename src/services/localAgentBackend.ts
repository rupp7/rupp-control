import type { ServiceHealth, ServiceHealthCheck } from "./types";

export const getLocalAgentBackendHealth: ServiceHealthCheck = (): ServiceHealth => ({
  id: "local-agent-backend",
  label: "Local Agent Backend",
  status: "not_configured",
  detail: "Local agent server endpoint not configured",
});
