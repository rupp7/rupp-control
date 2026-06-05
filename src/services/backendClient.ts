import type {
  ActivityLogEntry,
  AgentExecutionResult,
  AgentArtifact,
  AgentArtifactPatch,
  AgentWorkspace,
  AgentWorkspaceEvent,
  AlfonzoStatus,
  AgentRuntimeProfile,
  AgentFeedback,
  AgentFeedbackRating,
  AgentPerformanceSummary,
  AutonomousRoutine,
  AutonomousRoutinePatch,
  AutonomousRunCycle,
  AutonomousRunState,
  BusinessLead,
  BackupResponse,
  CommandCenterResponse,
  DatabaseStatus,
  DigitalPresenceAudit,
  Division,
  EcommerceFeedback,
  EcommerceFeedbackType,
  EcommerceNiche,
  EcommercePlatformFocus,
  EcommerceProductIdea,
  EcommerceWorkflowRun,
  EndToEndWorkflowRun,
  ExecutionOptimizationRecommendation,
  ExecutionSettings,
  ExecutionSettingsPatch,
  ExecutionStatus,
  LearningMemory,
  LearningInsight,
  LeadFeedback,
  LeadFeedbackType,
  LiveOperationsSettings,
  LiveOperationsSettingsPatch,
  LiveOperationsStatus,
  LiveRunCostPreview,
  LiveRunCostPreviewRequest,
  LiveAlfonzoTestResult,
  LocalMarketProfile,
  MarketOpportunity,
  AdminTask,
  AdminTaskCreate,
  CostDecision,
  CostGovernanceSettings,
  CostGovernanceSettingsPatch,
  CostSummary,
  MailDraft,
  MailDraftCreate,
  GmailAuthUrlResponse,
  GmailMessageDetail,
  MailMessageSummary,
  MailProviderStatus,
  MailWorkflowRun,
  ModelProvider,
  ModelPricingConfig,
  ModelPricingConfigPatch,
  ModelRoleConfig,
  ModelRoleConfigPatch,
  ModelRouteDecision,
  Mission,
  OperatorAssessment,
  MissionFeedback,
  MissionFeedbackRating,
  MissionPlan,
  MissionPlanDetail,
  ApprovalGate,
  OrchestratorRun,
  RecommendationDecision,
  RecommendationFeedback,
  OllamaHealth,
  OllamaBenchmarkResult,
  OllamaModelInfo,
  OpenAIProviderSettings,
  OpenAIProviderSettingsPatch,
  OpenAIProviderStatus,
  OpenAIKeychainStatus,
  OperationsActivitySummary,
  OperationsLiveSummary,
  ProductionReadinessStatus,
  RouteFeedback,
  RouteFeedbackRating,
  ScoringAdjustment,
  SlackChannelMapping,
  SlackChannelMappingCreate,
  SlackChannel,
  SlackCommandRecord,
  SlackMessageRecord,
  SlackProviderStatus,
  SlackSocketStatus,
  SystemExportResponse,
  ToolAccessDecision,
  ToolDefinition,
  ToolExecutionRecord,
  ToolPermission,
  RealDataSettings,
  RealDataSettingsPatch,
  SourceReadinessItem,
  TrendItem,
  UsageLedgerEntry,
  IntegrityCheckResponse,
  IPRiskReview,
  KanbanBoard,
  KanbanCard,
  KanbanCardCreate,
  ListingDraft,
  WebsiteAudit,
  WorkflowStartRequest,
  WorkflowTemplate,
  PricingAnalysis,
  ProductConcept,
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

async function request<T>(path: string, init?: RequestInit, timeoutMs = 2500): Promise<T> {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), timeoutMs);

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
      let message = `Backend request failed with ${response.status}`;
      try {
        const payload = (await response.json()) as { message?: string; recommendedAction?: string };
        message = [payload.message, payload.recommendedAction].filter(Boolean).join(" ");
      } catch {
        // Keep the HTTP status fallback when the backend is unavailable or returns non-JSON.
      }
      throw new Error(message);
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

export async function assessBossAgentCommand(userCommand: string): Promise<OperatorAssessment> {
  return request<OperatorAssessment>("/boss-agent/assess", {
    method: "POST",
    body: JSON.stringify({ userCommand }),
  }, 70000);
}

export async function submitCommandCenterCommand(command: string): Promise<CommandCenterResponse> {
  return request<CommandCenterResponse>("/command-center/submit", {
    method: "POST",
    body: JSON.stringify({ command }),
  }, 90000);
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
  }, 70000);
}

export async function runOrchestratorPlan(missionPlanId: string): Promise<OrchestratorRun> {
  return request<OrchestratorRun>(`/orchestrator/run/${missionPlanId}`, { method: "POST" }, 90000);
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

export async function fetchTools(): Promise<ToolDefinition[]> {
  return request<ToolDefinition[]>("/tools");
}

export async function fetchToolPermissions(): Promise<ToolPermission[]> {
  return request<ToolPermission[]>("/tools/permissions");
}

export async function fetchToolExecutions(): Promise<ToolExecutionRecord[]> {
  return request<ToolExecutionRecord[]>("/tools/executions");
}

export async function fetchToolAccessDecisions(): Promise<ToolAccessDecision[]> {
  return request<ToolAccessDecision[]>("/tools/access-decisions");
}

export async function checkToolAccess(input: {
  toolId: string;
  agentName: string;
  division: string;
  requestedAction: string;
  missionPlanId?: string;
  missionStepId?: string;
  riskLevel: "low" | "medium" | "high" | "critical";
}): Promise<ToolAccessDecision> {
  return request<ToolAccessDecision>("/tools/check-access", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function executeTool(input: {
  toolId: string;
  agentName: string;
  division: string;
  requestedAction: string;
  missionPlanId?: string;
  missionStepId?: string;
  riskLevel: "low" | "medium" | "high" | "critical";
  inputPreview?: string;
}): Promise<ToolExecutionRecord> {
  return request<ToolExecutionRecord>("/tools/execute", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function fetchSlackStatus(): Promise<SlackProviderStatus> {
  return request<SlackProviderStatus>("/slack/status");
}

export async function testSlackProvider(): Promise<SlackProviderStatus> {
  return request<SlackProviderStatus>("/slack/test", { method: "POST" }, 10000);
}

export async function fetchSlackSocketStatus(): Promise<SlackSocketStatus> {
  return request<SlackSocketStatus>("/slack/socket/status");
}

export async function fetchSlackChannels(): Promise<SlackChannel[]> {
  return request<SlackChannel[]>("/slack/channels", undefined, 10000);
}

export async function fetchSlackChannelMappings(): Promise<SlackChannelMapping[]> {
  return request<SlackChannelMapping[]>("/slack/channel-mappings");
}

export async function createSlackChannelMapping(input: SlackChannelMappingCreate): Promise<SlackChannelMapping> {
  return request<SlackChannelMapping>("/slack/channel-mappings", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function patchSlackChannelMapping(
  mappingId: string,
  patch: Partial<SlackChannelMappingCreate>,
): Promise<SlackChannelMapping> {
  return request<SlackChannelMapping>(`/slack/channel-mappings/${mappingId}`, {
    method: "PATCH",
    body: JSON.stringify(patch),
  });
}

export async function postSlackTestMessage(channelId?: string): Promise<SlackMessageRecord> {
  return request<SlackMessageRecord>("/slack/post-test-message", {
    method: "POST",
    body: JSON.stringify({ channelId }),
  }, 10000);
}

export async function fetchSlackMessages(): Promise<SlackMessageRecord[]> {
  return request<SlackMessageRecord[]>("/slack/messages");
}

export async function fetchSlackCommands(): Promise<SlackCommandRecord[]> {
  return request<SlackCommandRecord[]>("/slack/commands");
}

export async function syncSlackAgentEvent(eventId: string, channelPurpose = "agent_activity"): Promise<SlackMessageRecord> {
  return request<SlackMessageRecord>("/slack/sync-agent-event", {
    method: "POST",
    body: JSON.stringify({ eventId, channelPurpose }),
  }, 10000);
}

export async function syncSlackApproval(approvalGateId: string, channelPurpose = "approvals"): Promise<SlackMessageRecord> {
  return request<SlackMessageRecord>("/slack/sync-approval", {
    method: "POST",
    body: JSON.stringify({ approvalGateId, channelPurpose }),
  }, 10000);
}

export async function fetchKanbanBoards(): Promise<KanbanBoard[]> {
  return request<KanbanBoard[]>("/kanban/boards");
}

export async function createKanbanBoard(input: { name: string; division?: string }): Promise<KanbanBoard> {
  return request<KanbanBoard>("/kanban/boards", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function fetchKanbanCards(boardId: string): Promise<KanbanCard[]> {
  return request<KanbanCard[]>(`/kanban/boards/${boardId}/cards`);
}

export async function createKanbanCard(boardId: string, input: KanbanCardCreate): Promise<KanbanCard> {
  return request<KanbanCard>(`/kanban/boards/${boardId}/cards`, {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function patchKanbanCard(cardId: string, patch: Partial<KanbanCardCreate>): Promise<KanbanCard> {
  return request<KanbanCard>(`/kanban/cards/${cardId}`, {
    method: "PATCH",
    body: JSON.stringify(patch),
  });
}

export async function syncKanbanCardToSlack(cardId: string): Promise<SlackMessageRecord> {
  return request<SlackMessageRecord>(`/kanban/cards/${cardId}/sync-to-slack`, { method: "POST" }, 10000);
}

export async function fetchOperationsLiveSummary(): Promise<OperationsLiveSummary> {
  return request<OperationsLiveSummary>("/operations/live-summary");
}

export async function fetchProductionReadiness(): Promise<ProductionReadinessStatus> {
  return request<ProductionReadinessStatus>("/system/production-readiness");
}

export async function fetchOllamaHealth(): Promise<OllamaHealth> {
  return request<OllamaHealth>("/providers/ollama/health");
}

export async function fetchOllamaModels(): Promise<OllamaModelInfo[]> {
  return request<OllamaModelInfo[]>("/providers/ollama/models");
}

export async function fetchOpenAIProviderStatus(): Promise<OpenAIProviderStatus> {
  return request<OpenAIProviderStatus>("/providers/openai/status");
}

export async function fetchOpenAIKeychainStatus(): Promise<OpenAIKeychainStatus> {
  return request<OpenAIKeychainStatus>("/providers/openai/keychain-status");
}

export async function storeOpenAIKeychainKey(apiKey: string): Promise<OpenAIKeychainStatus> {
  return request<OpenAIKeychainStatus>("/providers/openai/keychain", {
    method: "POST",
    body: JSON.stringify({ apiKey }),
  });
}

export async function deleteOpenAIKeychainKey(): Promise<OpenAIKeychainStatus> {
  return request<OpenAIKeychainStatus>("/providers/openai/keychain", {
    method: "DELETE",
    body: JSON.stringify({}),
  });
}

export async function fetchMailProviderStatus(): Promise<MailProviderStatus> {
  return request<MailProviderStatus>("/mail/provider-status");
}

export async function testMailProvider(): Promise<MailProviderStatus> {
  return request<MailProviderStatus>("/mail/provider/test", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function fetchGmailStatus(): Promise<MailProviderStatus> {
  return request<MailProviderStatus>("/mail/gmail/status");
}

export async function fetchGmailAuthUrl(): Promise<GmailAuthUrlResponse> {
  return request<GmailAuthUrlResponse>("/mail/gmail/auth-url");
}

export async function disconnectGmail(): Promise<MailProviderStatus> {
  return request<MailProviderStatus>("/mail/gmail/disconnect", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function testGmailProvider(): Promise<MailProviderStatus> {
  return request<MailProviderStatus>("/mail/gmail/test", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function fetchGmailMessages(limit = 10): Promise<MailMessageSummary[]> {
  return request<MailMessageSummary[]>(`/mail/gmail/messages?limit=${limit}`);
}

export async function fetchGmailMessageDetail(messageId: string): Promise<GmailMessageDetail> {
  return request<GmailMessageDetail>(`/mail/gmail/messages/${messageId}`);
}

export async function createGmailDraft(input: { localDraftId?: string; relatedMessageId?: string; to?: string; subject?: string; body?: string; purpose?: string; tone?: string }): Promise<MailDraft> {
  return request<MailDraft>("/mail/gmail/create-draft", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function requestGmailSendApproval(draftId: string): Promise<MailDraft> {
  return request<MailDraft>(`/mail/gmail/drafts/${draftId}/request-send-approval`, {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function sendApprovedGmailDraft(draftId: string): Promise<MailDraft> {
  return request<MailDraft>(`/mail/gmail/drafts/${draftId}/send-approved`, {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function fetchMailMessages(): Promise<MailMessageSummary[]> {
  return request<MailMessageSummary[]>("/mail/messages");
}

export async function importSampleMailMessages(): Promise<MailMessageSummary[]> {
  return request<MailMessageSummary[]>("/mail/messages/import-sample", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function fetchMailDrafts(): Promise<MailDraft[]> {
  return request<MailDraft[]>("/mail/drafts");
}

export async function createMailDraft(input: MailDraftCreate): Promise<MailDraft> {
  return request<MailDraft>("/mail/drafts", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function requestMailSendApproval(draftId: string): Promise<MailDraft> {
  return request<MailDraft>(`/mail/drafts/${draftId}/request-send-approval`, {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function sendApprovedMailDraft(draftId: string): Promise<MailDraft> {
  return request<MailDraft>(`/mail/drafts/${draftId}/send-approved`, {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function fetchAdminTasks(): Promise<AdminTask[]> {
  return request<AdminTask[]>("/admin/tasks");
}

export async function createAdminTask(input: AdminTaskCreate): Promise<AdminTask> {
  return request<AdminTask>("/admin/tasks", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function runMailAdminReview(input: {
  goal?: string;
  mode: "sample" | "manual" | "provider";
  maxMessages?: number;
}): Promise<MailWorkflowRun> {
  return request<MailWorkflowRun>("/workflows/mail-admin-review", {
    method: "POST",
    body: JSON.stringify(input),
  }, 90000);
}

export async function fetchEcommerceIdeas(): Promise<EcommerceProductIdea[]> {
  return request<EcommerceProductIdea[]>("/ecommerce/ideas");
}

export async function fetchEcommerceNiches(): Promise<EcommerceNiche[]> {
  return request<EcommerceNiche[]>("/ecommerce/niches");
}

export async function fetchProductConcepts(): Promise<ProductConcept[]> {
  return request<ProductConcept[]>("/ecommerce/product-concepts");
}

export async function fetchListingDrafts(): Promise<ListingDraft[]> {
  return request<ListingDraft[]>("/ecommerce/listing-drafts");
}

export async function fetchPricingAnalyses(): Promise<PricingAnalysis[]> {
  return request<PricingAnalysis[]>("/ecommerce/pricing-analyses");
}

export async function fetchIPRiskReviews(): Promise<IPRiskReview[]> {
  return request<IPRiskReview[]>("/ecommerce/ip-risk-reviews");
}

export async function runEcommerceOpportunityScan(input: {
  goal: string;
  platformFocus: EcommercePlatformFocus;
  niche?: string;
  maxIdeas?: number;
  mode: "placeholder" | "manual" | "researched" | "model_generated";
}): Promise<EcommerceWorkflowRun> {
  return request<EcommerceWorkflowRun>("/workflows/ecommerce-opportunity-scan", {
    method: "POST",
    body: JSON.stringify(input),
  }, 90000);
}

export async function createEcommerceConcept(ideaId: string): Promise<ProductConcept> {
  return request<ProductConcept>(`/ecommerce/ideas/${ideaId}/create-concept`, { method: "POST" });
}

export async function draftEcommerceListing(ideaId: string): Promise<ListingDraft> {
  return request<ListingDraft>(`/ecommerce/ideas/${ideaId}/draft-listing`, { method: "POST" });
}

export async function createEcommercePricingAnalysis(ideaId: string): Promise<PricingAnalysis> {
  return request<PricingAnalysis>(`/ecommerce/ideas/${ideaId}/pricing-analysis`, { method: "POST" });
}

export async function runEcommerceIPRiskReview(ideaId: string): Promise<IPRiskReview> {
  return request<IPRiskReview>(`/ecommerce/ideas/${ideaId}/ip-risk-review`, { method: "POST" });
}

export async function patchEcommerceIdea(ideaId: string, input: Partial<EcommerceProductIdea>): Promise<EcommerceProductIdea> {
  return request<EcommerceProductIdea>(`/ecommerce/ideas/${ideaId}`, {
    method: "PATCH",
    body: JSON.stringify(input),
  });
}

export async function submitEcommerceFeedback(input: {
  relatedIdeaId?: string;
  relatedListingDraftId?: string;
  feedbackType: EcommerceFeedbackType;
  notes?: string;
}): Promise<EcommerceFeedback> {
  return request<EcommerceFeedback>("/ecommerce/feedback", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export async function fetchEcommerceFeedback(): Promise<EcommerceFeedback[]> {
  return request<EcommerceFeedback[]>("/ecommerce/feedback");
}

export async function testOpenAIProvider(): Promise<OpenAIProviderStatus> {
  return request<OpenAIProviderStatus>("/providers/openai/test", {
    method: "POST",
    body: JSON.stringify({}),
  }, 30000);
}

export async function patchOpenAIProviderSettings(input: OpenAIProviderSettingsPatch): Promise<OpenAIProviderSettings> {
  return request<OpenAIProviderSettings>("/providers/openai/settings", {
    method: "PATCH",
    body: JSON.stringify(input),
  });
}

export async function generateWithOllama(input: {
  prompt: string;
  model?: string;
  systemPrompt?: string;
  timeoutSeconds?: number;
}): Promise<{ provider: string; model: string; output: string; status: "completed" | "failed"; detail: string }> {
  return request("/providers/ollama/generate", {
    method: "POST",
    body: JSON.stringify(input),
  }, 70000);
}

export async function benchmarkOllamaModel(input: {
  model: string;
  prompt?: string;
  timeoutSeconds?: number;
}): Promise<OllamaBenchmarkResult> {
  return request<OllamaBenchmarkResult>("/providers/ollama/benchmark", {
    method: "POST",
    body: JSON.stringify(input),
  }, 130000);
}

export async function benchmarkAllOllamaModels(): Promise<OllamaBenchmarkResult[]> {
  return request<OllamaBenchmarkResult[]>("/providers/ollama/benchmark-all", {
    method: "POST",
    body: JSON.stringify({}),
  }, 180000);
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

export async function fetchAutonomousRunState(): Promise<AutonomousRunState> {
  return request<AutonomousRunState>("/autonomous/run-state");
}

export async function startAutonomousRun(): Promise<AutonomousRunCycle> {
  return request<AutonomousRunCycle>("/autonomous/run", {
    method: "POST",
    body: JSON.stringify({}),
  }, 120000);
}

export async function pauseAutonomousRun(): Promise<AutonomousRunState> {
  return request<AutonomousRunState>("/autonomous/pause", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function stopAutonomousRun(): Promise<AutonomousRunState> {
  return request<AutonomousRunState>("/autonomous/stop", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function resumeAutonomousRun(): Promise<AutonomousRunState> {
  return request<AutonomousRunState>("/autonomous/resume", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function fetchAutonomousCycles(): Promise<AutonomousRunCycle[]> {
  return request<AutonomousRunCycle[]>("/autonomous/cycles");
}

export async function fetchAutonomousRoutines(): Promise<AutonomousRoutine[]> {
  return request<AutonomousRoutine[]>("/autonomous/routines");
}

export async function patchAutonomousRoutine(routineId: string, input: AutonomousRoutinePatch): Promise<AutonomousRoutine> {
  return request<AutonomousRoutine>(`/autonomous/routines/${routineId}`, {
    method: "PATCH",
    body: JSON.stringify(input),
  });
}

export async function fetchExecutionSettings(): Promise<ExecutionSettings> {
  return request<ExecutionSettings>("/execution-settings");
}

export async function patchExecutionSettings(input: ExecutionSettingsPatch): Promise<ExecutionSettings> {
  return request<ExecutionSettings>("/execution-settings", {
    method: "PATCH",
    body: JSON.stringify(input),
  });
}

export async function resetExecutionSettings(): Promise<ExecutionSettings> {
  return request<ExecutionSettings>("/execution-settings/reset-defaults", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function fetchExecutionStatus(): Promise<ExecutionStatus> {
  return request<ExecutionStatus>("/execution-status");
}

export async function fetchAlfonzoStatus(): Promise<AlfonzoStatus> {
  return request<AlfonzoStatus>("/alfonzo/status");
}

export async function recommendExecutionSettings(): Promise<ExecutionOptimizationRecommendation[]> {
  return request<ExecutionOptimizationRecommendation[]>("/execution/recommend-settings", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function optimizeExecutionForMachine(): Promise<ExecutionSettings> {
  return request<ExecutionSettings>("/execution/optimize-for-machine", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function getDatabaseStatus(): Promise<DatabaseStatus> {
  return request<DatabaseStatus>("/system/database-status");
}

export async function exportSystemData(): Promise<SystemExportResponse> {
  return request<SystemExportResponse>("/system/export", undefined, 70000);
}

export async function createSystemBackup(): Promise<BackupResponse> {
  return request<BackupResponse>("/system/backup", {
    method: "POST",
    body: JSON.stringify({}),
  }, 70000);
}

export async function runIntegrityCheck(): Promise<IntegrityCheckResponse> {
  return request<IntegrityCheckResponse>("/system/integrity-check");
}

export async function resetBackendLocalData(input: {
  confirmation: string;
  createBackup: boolean;
}): Promise<{ success: boolean; backupPath?: string; resetAt: string; warnings: string[] }> {
  return request("/system/reset-local-data", {
    method: "POST",
    body: JSON.stringify(input),
  }, 70000);
}

export async function executeAgent(input: {
  agentName: string;
  division: string;
  taskType: string;
  prompt: string;
  missionPlanId?: string;
  missionStepId?: string;
  riskLevel: "low" | "medium" | "high" | "critical";
  requiredCapabilities: string[];
  context?: Record<string, unknown>;
}): Promise<AgentExecutionResult> {
  return request<AgentExecutionResult>("/agents/execute", {
    method: "POST",
    body: JSON.stringify(input),
  }, 70000);
}

export async function fetchAgentExecutions(): Promise<AgentExecutionResult[]> {
  return request<AgentExecutionResult[]>("/agents/executions");
}

export async function submitAgentFeedback(input: {
  agentName: string;
  division: string;
  missionPlanId?: string;
  missionStepId?: string;
  relatedLeadId?: string;
  relatedRouteDecisionId?: string;
  rating: AgentFeedbackRating;
  feedbackText?: string;
}): Promise<AgentFeedback> {
  return request<AgentFeedback>("/feedback/agent", { method: "POST", body: JSON.stringify(input) });
}

export async function fetchAgentFeedback(): Promise<AgentFeedback[]> {
  return request<AgentFeedback[]>("/feedback/agent");
}

export async function submitMissionFeedback(input: {
  missionPlanId: string;
  rating: MissionFeedbackRating;
  feedbackText?: string;
}): Promise<MissionFeedback> {
  return request<MissionFeedback>("/feedback/mission", { method: "POST", body: JSON.stringify(input) });
}

export async function fetchMissionFeedback(): Promise<MissionFeedback[]> {
  return request<MissionFeedback[]>("/feedback/mission");
}

export async function submitLeadFeedback(input: {
  leadId: string;
  feedbackType: LeadFeedbackType;
  notes?: string;
}): Promise<LeadFeedback> {
  return request<LeadFeedback>("/feedback/lead", { method: "POST", body: JSON.stringify(input) });
}

export async function fetchLeadFeedback(): Promise<LeadFeedback[]> {
  return request<LeadFeedback[]>("/feedback/lead");
}

export async function submitRecommendationFeedback(input: {
  recommendationText: string;
  userDecision: RecommendationDecision;
  relatedLeadId?: string;
  relatedMissionPlanId?: string;
  relatedOpportunityId?: string;
  reason?: string;
}): Promise<RecommendationFeedback> {
  return request<RecommendationFeedback>("/feedback/recommendation", { method: "POST", body: JSON.stringify(input) });
}

export async function fetchRecommendationFeedback(): Promise<RecommendationFeedback[]> {
  return request<RecommendationFeedback[]>("/feedback/recommendation");
}

export async function submitRouteFeedback(input: {
  routeDecisionId: string;
  agentName: string;
  selectedProvider: string;
  selectedModel: string;
  taskType: string;
  rating: RouteFeedbackRating;
  notes?: string;
}): Promise<RouteFeedback> {
  return request<RouteFeedback>("/feedback/route", { method: "POST", body: JSON.stringify(input) });
}

export async function fetchRouteFeedback(): Promise<RouteFeedback[]> {
  return request<RouteFeedback[]>("/feedback/route");
}

export async function fetchLearningInsights(): Promise<LearningInsight[]> {
  return request<LearningInsight[]>("/learning/insights");
}

export async function generateLearningInsights(): Promise<LearningInsight[]> {
  return request<LearningInsight[]>("/learning/insights/generate", { method: "POST", body: JSON.stringify({}) });
}

export async function fetchScoringAdjustments(): Promise<ScoringAdjustment[]> {
  return request<ScoringAdjustment[]>("/learning/scoring-adjustments");
}

export async function recalculateScoringAdjustments(): Promise<ScoringAdjustment[]> {
  return request<ScoringAdjustment[]>("/learning/scoring-adjustments/recalculate", { method: "POST", body: JSON.stringify({}) });
}

export async function fetchAgentPerformance(): Promise<AgentPerformanceSummary[]> {
  return request<AgentPerformanceSummary[]>("/learning/agent-performance");
}

export async function recalculateAgentPerformance(): Promise<AgentPerformanceSummary[]> {
  return request<AgentPerformanceSummary[]>("/learning/agent-performance/recalculate", { method: "POST", body: JSON.stringify({}) });
}

export async function fetchModelRoleConfigs(): Promise<ModelRoleConfig[]> {
  return request<ModelRoleConfig[]>("/model-roles");
}

export async function patchModelRoleConfig(roleId: string, patch: ModelRoleConfigPatch): Promise<ModelRoleConfig> {
  return request<ModelRoleConfig>(`/model-roles/${roleId}`, { method: "PATCH", body: JSON.stringify(patch) });
}

export async function fetchCostSettings(): Promise<CostGovernanceSettings> {
  return request<CostGovernanceSettings>("/cost/settings");
}

export async function patchCostSettings(patch: CostGovernanceSettingsPatch): Promise<CostGovernanceSettings> {
  return request<CostGovernanceSettings>("/cost/settings", { method: "PATCH", body: JSON.stringify(patch) });
}

export async function fetchCostUsage(): Promise<UsageLedgerEntry[]> {
  return request<UsageLedgerEntry[]>("/cost/usage");
}

export async function fetchCostSummary(): Promise<CostSummary> {
  return request<CostSummary>("/cost/summary");
}

export async function checkModelCost(input: {
  provider: string;
  model: string;
  agentName?: string;
  taskType?: string;
  inputCharacters?: number;
  outputCharacters?: number;
}): Promise<CostDecision> {
  return request<CostDecision>("/cost/check", { method: "POST", body: JSON.stringify(input) });
}

export async function resetLocalUsageLedger(): Promise<{ status: string; message: string }> {
  return request<{ status: string; message: string }>("/cost/reset-local-usage-ledger", { method: "POST", body: JSON.stringify({}) });
}

export async function fetchOpenAIModelsConfig(): Promise<ModelPricingConfig[]> {
  return request<ModelPricingConfig[]>("/providers/openai/models-config");
}

export async function patchOpenAIModelConfig(configId: string, patch: ModelPricingConfigPatch): Promise<ModelPricingConfig> {
  return request<ModelPricingConfig>(`/providers/openai/models-config/${configId}`, { method: "PATCH", body: JSON.stringify(patch) });
}

export async function fetchRealDataSettings(): Promise<RealDataSettings> {
  return request<RealDataSettings>("/real-data-settings");
}

export async function patchRealDataSettings(patch: RealDataSettingsPatch): Promise<RealDataSettings> {
  return request<RealDataSettings>("/real-data-settings", { method: "PATCH", body: JSON.stringify(patch) });
}

export async function fetchLiveOperationsSettings(): Promise<LiveOperationsSettings> {
  return request<LiveOperationsSettings>("/live-operations/settings");
}

export async function patchLiveOperationsSettings(patch: LiveOperationsSettingsPatch): Promise<LiveOperationsSettings> {
  return request<LiveOperationsSettings>("/live-operations/settings", { method: "PATCH", body: JSON.stringify(patch) });
}

export async function fetchLiveOperationsStatus(): Promise<LiveOperationsStatus> {
  return request<LiveOperationsStatus>("/live-operations/status");
}

export async function enableGuidedLiveOperations(): Promise<LiveOperationsStatus> {
  return request<LiveOperationsStatus>("/live-operations/enable-guided-live", { method: "POST", body: JSON.stringify({}) });
}

export async function enableLivePilotOperations(): Promise<LiveOperationsStatus> {
  return request<LiveOperationsStatus>("/live-operations/enable-live-pilot", { method: "POST", body: JSON.stringify({}) });
}

export async function previewLiveRunCost(input: LiveRunCostPreviewRequest): Promise<LiveRunCostPreview> {
  return request<LiveRunCostPreview>("/live-operations/preview-run-cost", { method: "POST", body: JSON.stringify(input) });
}

export async function testAlfonzoLive(): Promise<LiveAlfonzoTestResult> {
  return request<LiveAlfonzoTestResult>("/live-operations/test-alfonzo-live", { method: "POST", body: JSON.stringify({}) });
}

export async function pauseLiveOperations(): Promise<LiveOperationsSettings> {
  return request<LiveOperationsSettings>("/live-operations/pause", { method: "POST", body: JSON.stringify({}) });
}

export async function fetchSourceReadiness(): Promise<SourceReadinessItem[]> {
  return request<SourceReadinessItem[]>("/live-operations/source-readiness");
}

export async function fetchOperationsActivitySummary(): Promise<OperationsActivitySummary> {
  return request<OperationsActivitySummary>("/operations/activity-summary");
}

export async function fetchApprovals(): Promise<ApprovalGate[]> {
  return request<ApprovalGate[]>("/approvals");
}

export async function fetchPendingApprovals(): Promise<ApprovalGate[]> {
  return request<ApprovalGate[]>("/approvals/pending");
}

export async function fetchAgentWorkspaces(): Promise<AgentWorkspace[]> {
  return request<AgentWorkspace[]>("/agent-workspaces");
}

export async function fetchAgentWorkspaceEvents(agentName: string): Promise<AgentWorkspaceEvent[]> {
  return request<AgentWorkspaceEvent[]>(`/agent-workspaces/${encodeURIComponent(agentName)}/events`);
}

export async function fetchAllAgentWorkspaceEvents(): Promise<AgentWorkspaceEvent[]> {
  return request<AgentWorkspaceEvent[]>("/agent-workspace-events");
}

export async function fetchAgentArtifacts(): Promise<AgentArtifact[]> {
  return request<AgentArtifact[]>("/agent-artifacts");
}

export async function patchAgentArtifact(artifactId: string, patch: AgentArtifactPatch): Promise<AgentArtifact> {
  return request<AgentArtifact>(`/agent-artifacts/${artifactId}`, { method: "PATCH", body: JSON.stringify(patch) });
}

export async function reviewAgentArtifact(artifactId: string): Promise<AgentArtifact> {
  return request<AgentArtifact>(`/agent-artifacts/${artifactId}/review`, { method: "POST", body: JSON.stringify({}) });
}

export async function approveAgentArtifact(artifactId: string): Promise<AgentArtifact> {
  return request<AgentArtifact>(`/agent-artifacts/${artifactId}/approve`, { method: "POST", body: JSON.stringify({}) });
}

export async function rejectAgentArtifact(artifactId: string): Promise<AgentArtifact> {
  return request<AgentArtifact>(`/agent-artifacts/${artifactId}/reject`, { method: "POST", body: JSON.stringify({}) });
}

export async function fetchWorkflowTemplates(): Promise<WorkflowTemplate[]> {
  return request<WorkflowTemplate[]>("/workflow-templates");
}

export async function startWorkflowTemplate(templateId: string, input: WorkflowStartRequest): Promise<EndToEndWorkflowRun> {
  return request<EndToEndWorkflowRun>(`/workflow-templates/${templateId}/start`, { method: "POST", body: JSON.stringify(input) }, 90000);
}

export async function fetchWorkflowRuns(): Promise<EndToEndWorkflowRun[]> {
  return request<EndToEndWorkflowRun[]>("/workflow-runs");
}
