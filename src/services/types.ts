export type ServiceConnectionStatus = "connected" | "configured" | "enabled" | "disabled" | "disconnected" | "not_configured" | "unavailable" | "error";

export interface ServiceHealth {
  id: string;
  label: string;
  status: ServiceConnectionStatus;
  detail: string;
}

export type ServiceHealthCheck = () => ServiceHealth;
