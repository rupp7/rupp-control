import type { ServiceHealth, ServiceHealthCheck } from "./types";

export const getNewsHealth: ServiceHealthCheck = (): ServiceHealth => ({
  id: "news",
  label: "News / RSS",
  status: "not_configured",
  detail: "News sources and RSS feeds not configured",
});
