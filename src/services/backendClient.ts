import type {
  ActivityLogEntry,
  AgentRuntimeProfile,
  BusinessLead,
  DigitalPresenceAudit,
  Division,
  LearningMemory,
  LocalMarketProfile,
  MarketOpportunity,
  ModelProvider,
  ModelRouteDecision,
  Mission,
  MissionPlan,
  MissionPlanDetail,
  ApprovalGate,
  OrchestratorRun,
  TrendItem,
  WebsiteAudit,
} from "../types/mission";

const BACKEND_BASE_URL = "http://127.0.0.1:8765";

interface BackendWorkflowRun {
  id: string;
  workflowName: string;
  status: "queued" | "running" | "completed" | "failed";
  createdAt: string;
  updatedAt: string;
  logs: ActivityLogEntry[];
  createdLeadIds: string[];
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), 2500);

  try {
    const response = await fetch(`${BACKEND_BASE_URL}${path}`, {
      ...init,
      signal: controller.signal,
      headers: {
        "Content-Type": "application/json",
        ...init?.headers,
      },
    });

    if (!response.ok) {
      throw new Error(`Backend request failed with ${response.status}`);
    }

    return (await response.json()) as T;
  } finally {
    window.clearTimeout(timeout);
  }
}

export async function checkBackendHealth(): Promise<boolean> {
  const health = await request<{ status: string }>("/health");
  return health.status === "ok";
}

export async function runBackendLocalBusinessScan(): Promise<BackendWorkflowRun> {
  return request<BackendWorkflowRun>("/workflows/local-business-scan", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function fetchBackendLeads(): Promise<BusinessLead[]> {
  return request<BusinessLead[]>("/leads");
}

export async function runBackendMarketTrendsScan(): Promise<{
  id: string;
  logs: ActivityLogEntry[];
  trendItemIds: string[];
  opportunityIds: string[];
}> {
  return request("/workflows/market-trends-scan", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function fetchBackendTrends(): Promise<TrendItem[]> {
  return request<TrendItem[]>("/trends");
}

export async function fetchBackendOpportunities(): Promise<MarketOpportunity[]> {
  return request<MarketOpportunity[]>("/opportunities");
}

export async function generateBackendMissionsFromOpportunities(): Promise<Mission[]> {
  return request<Mission[]>("/opportunities/generate-missions", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function runBackendLocalBusinessScout(input: {
  niche: string;
  location: string;
  sourceMode: "placeholder" | "manual" | "live_researched";
}): Promise<{ id: string; logs: ActivityLogEntry[]; createdLeadIds: string[] }> {
  return request("/workflows/local-business-scout", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function runFloridaBusinessIntelligenceScan(input: {
  city: "Jacksonville" | "Tallahassee" | "Orlando" | "Tampa" | "all";
  category?: string;
  opportunityType?: string;
  maxLeads?: number;
  mode: "placeholder" | "manual" | "imported" | "live_researched";
}): Promise<BackendWorkflowRun> {
  return request<BackendWorkflowRun>("/workflows/florida-business-intelligence-scan", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function runDigitalPresenceAudit(leadId: string): Promise<DigitalPresenceAudit> {
  return request<DigitalPresenceAudit>(`/leads/${leadId}/digital-presence-audit`, { method: "POST" });
}

export async function runWebsiteAudit(leadId: string): Promise<WebsiteAudit> {
  return request<WebsiteAudit>(`/leads/${leadId}/audit-website`, { method: "POST" });
}

export async function runNoWebsiteOpportunity(leadId: string): Promise<unknown> {
  return request(`/leads/${leadId}/no-website-opportunity`, { method: "POST" });
}

export async function generateLeadOffer(leadId: string): Promise<BusinessLead> {
  return request<BusinessLead>(`/leads/${leadId}/generate-offer`, { method: "POST" });
}

export async function draftLeadOutreach(leadId: string): Promise<BusinessLead> {
  return request<BusinessLead>(`/leads/${leadId}/draft-outreach`, { method: "POST" });
}

export async function recordLeadOutcome(
  leadId: string,
  input: { status: string; outcomeType: string; notes: string },
): Promise<unknown> {
  return request(`/leads/${leadId}/record-outcome`, {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function fetchWebsiteAudits(): Promise<WebsiteAudit[]> {
  return request<WebsiteAudit[]>("/website-audits");
}

export async function fetchLearningMemory(): Promise<LearningMemory[]> {
  return request<LearningMemory[]>("/learning-memory");
}

export async function summarizeLearningLessons(): Promise<LearningMemory[]> {
  return request<LearningMemory[]>("/learning-memory/summarize-lessons", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function generateMarketProfiles(): Promise<LocalMarketProfile[]> {
  return request<LocalMarketProfile[]>("/market-profiles/generate", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function createOrchestratorPlan(goal: string): Promise<MissionPlanDetail> {
  return request<MissionPlanDetail>("/orchestrator/plan", {
    method: "POST",
    body: JSON.stringify({ goal }),
  });
}

export async function runOrchestratorPlan(missionPlanId: string): Promise<OrchestratorRun> {
  return request<OrchestratorRun>(`/orchestrator/run/${missionPlanId}`, { method: "POST" });
}

export async function fetchMissionPlans(): Promise<MissionPlan[]> {
  return request<MissionPlan[]>("/mission-plans");
}

export async function fetchMissionPlan(missionPlanId: string): Promise<MissionPlanDetail> {
  return request<MissionPlanDetail>(`/mission-plans/${missionPlanId}`);
}

export async function fetchOrchestratorRuns(): Promise<OrchestratorRun[]> {
  return request<OrchestratorRun[]>("/orchestrator/runs");
}

export async function fetchApprovalGates(): Promise<ApprovalGate[]> {
  return request<ApprovalGate[]>("/approval-gates");
}

export async function approveApprovalGate(approvalGateId: string): Promise<ApprovalGate> {
  return request<ApprovalGate>(`/approval-gates/${approvalGateId}/approve`, { method: "POST" });
}

export async function rejectApprovalGate(approvalGateId: string): Promise<ApprovalGate> {
  return request<ApprovalGate>(`/approval-gates/${approvalGateId}/reject`, { method: "POST" });
}

export async function fetchDivisions(): Promise<Division[]> {
  return request<Division[]>("/divisions");
}

export async function fetchAgentRuntimeProfiles(): Promise<AgentRuntimeProfile[]> {
  return request<AgentRuntimeProfile[]>("/agent-runtime-profiles");
}

export async function fetchModelProviders(): Promise<ModelProvider[]> {
  return request<ModelProvider[]>("/model-providers");
}

export async function routeModel(input: {
  agentName: string;
  taskType: string;
  riskLevel: "low" | "medium" | "high" | "critical";
  costSensitivity: "low" | "medium" | "high";
  requiredCapabilities: string[];
}): Promise<ModelRouteDecision> {
  return request<ModelRouteDecision>("/model-router/route", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function fetchModelRouteDecisions(): Promise<ModelRouteDecision[]> {
  return request<ModelRouteDecision[]>("/model-router/decisions");
}
