import type { ServiceHealth, ServiceHealthCheck } from "./types";

export const getEcommerceHealth: ServiceHealthCheck = (): ServiceHealth => ({
  id: "ecommerce",
  label: "E-Commerce",
  status: "not_configured",
  detail: "Shopify, Etsy, and Printify credentials not configured",
});
