import type { ServiceHealth, ServiceHealthCheck } from "./types";

export const getFinanceHealth: ServiceHealthCheck = (): ServiceHealth => ({
  id: "finance",
  label: "Finance",
  status: "not_configured",
  detail: "Market data provider not configured",
});
