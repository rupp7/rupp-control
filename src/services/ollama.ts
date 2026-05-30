import type { ServiceHealth, ServiceHealthCheck } from "./types";

export const getOllamaHealth: ServiceHealthCheck = (): ServiceHealth => ({
  id: "ollama",
  label: "Ollama",
  status: "not_configured",
  detail: "Local model endpoint not configured",
});
