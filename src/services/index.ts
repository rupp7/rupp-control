import { getCodexHealth } from "./codex";
import { getEcommerceHealth } from "./ecommerce";
import { getFinanceHealth } from "./finance";
import { getLocalAgentBackendHealth } from "./localAgentBackend";
import { getN8nHealth } from "./n8n";
import { getNewsHealth } from "./news";
import { getOllamaHealth } from "./ollama";
import { getOpenClawHealth } from "./openClaw";
import type { ServiceHealth } from "./types";

export function getIntegrationHealth(): ServiceHealth[] {
  return [
    getCodexHealth(),
    getOllamaHealth(),
    getOpenClawHealth(),
    getN8nHealth(),
    getNewsHealth(),
    getEcommerceHealth(),
    getFinanceHealth(),
    getLocalAgentBackendHealth(),
  ];
}

export type { ServiceConnectionStatus, ServiceHealth } from "./types";
