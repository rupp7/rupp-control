import type { ServiceHealth, ServiceHealthCheck } from "./types";

export const getN8nHealth: ServiceHealthCheck = (): ServiceHealth => ({
  id: "n8n",
  label: "n8n",
  status: "not_configured",
  detail: "Workflow engine endpoint not configured",
});
