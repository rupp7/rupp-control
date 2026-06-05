import { useEffect, useMemo, useRef, useState } from "react";
import { AgentRegistry } from "./components/agents/AgentRegistry";
import { AgentHubsPanel } from "./components/agents/AgentHubsPanel";
import { ApprovalConsole } from "./components/approvals/ApprovalConsole";
import { ApprovalPanel } from "./components/approvals/ApprovalPanel";
import { BusinessOpportunitiesPanel } from "./components/business/BusinessOpportunitiesPanel";
import { CommandFloor } from "./components/command-floor/CommandFloor";
import { CommandFloor3D } from "./components/command-floor/CommandFloor3D";
import { CommandFloorPrototype } from "./components/command-floor/CommandFloorPrototype";
import { CommandFloorV2 } from "./components/command-floor/CommandFloorV2";
import { AlfonzoCommandCenter } from "./components/command/AlfonzoCommandCenter";
import { DoctrinePanel } from "./components/doctrine/DoctrinePanel";
import { ExecutionControlCenter } from "./components/execution/ExecutionControlCenter";
import { ModelCostControlCenter } from "./components/execution/ModelCostControlCenter";
import { DashboardGrid } from "./components/layout/DashboardGrid";
import { LiveOperationsPanel } from "./components/live/LiveOperationsPanel";
import { ActivityLog } from "./components/logs/ActivityLog";
import { MemoryPanel } from "./components/memory/MemoryPanel";
import { LearningCenterPanel } from "./components/learning/LearningCenterPanel";
import { MailAdminPanel } from "./components/mail/MailAdminPanel";
import { EcommerceDivisionPanel } from "./components/ecommerce/EcommerceDivisionPanel";
import { MissionCreator } from "./components/missions/MissionCreator";
import { MissionQueue } from "./components/missions/MissionQueue";
import { OperatorConsole } from "./components/operator/OperatorConsole";
import { AutonomousOperationsPanel } from "./components/orchestrator/AutonomousOperationsPanel";
import { RuntimePanels } from "./components/runtime/RuntimePanels";
import { GuardrailsPanel } from "./components/system/GuardrailsPanel";
import { IntegrationsPanel } from "./components/system/IntegrationsPanel";
import { SystemDataPanel } from "./components/system/SystemDataPanel";
import { ProductionReadinessPanel } from "./components/system/ProductionReadinessPanel";
import { SystemStatusPanel } from "./components/system/SystemStatusPanel";
import { ToolAccessCenter } from "./components/tools/ToolAccessCenter";
import { SlackKanbanPanel } from "./components/tools/SlackKanbanPanel";
import { MarketTrendsPanel } from "./components/trends/MarketTrendsPanel";
import { createSampleBusinessLeads } from "./data/sampleBusinessLeads";
import { seedAgents } from "./data/seedAgents";
import { getIntegrationHealth } from "./services";
import { checkBackendHealth, fetchBackendLeads, runBackendLocalBusinessScan } from "./services/backendClient";
import {
  assessBossAgentCommand,
  benchmarkAllOllamaModels,
  benchmarkOllamaModel,
  createAdminTask,
  createEcommerceConcept,
  createEcommercePricingAnalysis,
  createGmailDraft,
  createMailDraft,
  disconnectGmail,
  draftEcommerceListing,
  executeAgent,
  executeTool,
  fetchAlfonzoStatus,
  fetchBackendOpportunities,
  fetchBackendTrends,
  fetchAgentExecutions,
  fetchAdminTasks,
  fetchCostSettings,
  fetchCostSummary,
  fetchCostUsage,
  fetchLiveOperationsSettings,
  fetchLiveOperationsStatus,
  enableLivePilotOperations,
  previewLiveRunCost,
  testAlfonzoLive,
  fetchOpenAIKeychainStatus,
  fetchOperationsActivitySummary,
  fetchSourceReadiness,
  fetchEcommerceFeedback,
  fetchEcommerceIdeas,
  fetchEcommerceNiches,
  fetchLearningMemory,
  fetchListingDrafts,
  fetchMailDrafts,
  fetchMailMessages,
  fetchMailProviderStatus,
  fetchGmailAuthUrl,
  fetchGmailMessages,
  fetchGmailStatus,
  fetchOllamaHealth,
  fetchOllamaModels,
  fetchOpenAIProviderStatus,
  fetchOpenAIModelsConfig,
  fetchProductConcepts,
  fetchPricingAnalyses,
  fetchIPRiskReviews,
  fetchWebsiteAudits,
  generateWithOllama,
  draftLeadOutreach,
  approveApprovalGate,
  createOrchestratorPlan,
  createSystemBackup,
  generateBackendMissionsFromOpportunities,
  generateLeadOffer,
  fetchApprovalGates,
  fetchAgentRuntimeProfiles,
  fetchAgentWorkspaces,
  fetchAllAgentWorkspaceEvents,
  fetchAgentArtifacts,
  fetchWorkflowTemplates,
  fetchWorkflowRuns,
  fetchDivisions,
  fetchMissionPlan,
  fetchModelProviders,
  fetchModelRoleConfigs,
  fetchModelRouteDecisions,
  fetchAutonomousCycles,
  fetchAutonomousRoutines,
  fetchAutonomousRunState,
  fetchToolAccessDecisions,
  fetchToolExecutions,
  fetchToolPermissions,
  fetchTools,
  fetchOrchestratorRuns,
  fetchAgentFeedback,
  fetchAgentPerformance,
  fetchLeadFeedback,
  fetchLearningInsights,
  fetchMissionFeedback,
  fetchExecutionSettings,
  fetchExecutionStatus,
  getDatabaseStatus,
  fetchRecommendationFeedback,
  fetchRouteFeedback,
  fetchScoringAdjustments,
  fetchRealDataSettings,
  generateLearningInsights,
  importSampleMailMessages,
  optimizeExecutionForMachine,
  patchAutonomousRoutine,
  reviewAgentArtifact,
  approveAgentArtifact,
  rejectAgentArtifact,
  startWorkflowTemplate,
  patchCostSettings,
  patchEcommerceIdea,
  patchExecutionSettings,
  patchModelRoleConfig,
  patchOpenAIProviderSettings,
  patchRealDataSettings,
  patchLiveOperationsSettings,
  pauseAutonomousRun,
  recalculateAgentPerformance,
  recalculateScoringAdjustments,
  recommendExecutionSettings,
  rejectApprovalGate,
  requestMailSendApproval,
  resumeAutonomousRun,
  resetExecutionSettings,
  resetLocalUsageLedger,
  enableGuidedLiveOperations,
  pauseLiveOperations,
  resetBackendLocalData,
  runIntegrityCheck,
  runMailAdminReview,
  runEcommerceIPRiskReview,
  runEcommerceOpportunityScan,
  recordLeadOutcome,
  runDigitalPresenceAudit,
  runBackendLocalBusinessScout,
  runBackendMarketTrendsScan,
  runFloridaBusinessIntelligenceScan,
  runNoWebsiteOpportunity,
  runWebsiteAudit,
  runOrchestratorPlan,
  startAutonomousRun,
  stopAutonomousRun,
  sendApprovedMailDraft,
  sendApprovedGmailDraft,
  summarizeLearningLessons,
  submitAgentFeedback,
  submitLeadFeedback,
  submitMissionFeedback,
  submitRecommendationFeedback,
  submitRouteFeedback,
  submitCommandCenterCommand,
  submitEcommerceFeedback,
  testOpenAIProvider,
  testGmailProvider,
  storeOpenAIKeychainKey,
  exportSystemData,
} from "./services/backendClient";
import type { ServiceHealth } from "./services";
import { assessOperatorCommand } from "./services/operator";
import type {
  ActivityLogEntry,
  Agent,
  AgentArtifact,
  AgentWorkspace,
  AgentWorkspaceEvent,
  AgentExecutionResult,
  AgentFeedback,
  AgentFeedbackRating,
  AgentPerformanceSummary,
  AgentStatus,
  AlfonzoStatus,
  ApprovalGate,
  AgentRuntimeProfile,
  AutonomousRoutine,
  AutonomousRunCycle,
  AutonomousRunState,
  BusinessLead,
  BackupResponse,
  CommandCenterResponse,
  CostGovernanceSettings,
  CostGovernanceSettingsPatch,
  CostSummary,
  DatabaseStatus,
  Division,
  EcommerceFeedback,
  EcommerceFeedbackType,
  EcommerceNiche,
  EcommercePlatformFocus,
  EcommerceProductIdea,
  EcommerceWorkflowRun,
  ExecutionOptimizationRecommendation,
  ExecutionSettings,
  ExecutionSettingsPatch,
  ExecutionStatus,
  LeadFeedback,
  LeadFeedbackType,
  IntegrityCheckResponse,
  IPRiskReview,
  LearningInsight,
  LearningMemory,
  LiveOperationsSettings,
  LiveOperationsSettingsPatch,
  LiveOperationsStatus,
  LiveRunCostPreview,
  LiveAlfonzoTestResult,
  ListingDraft,
  MarketOpportunity,
  AdminTask,
  AdminTaskCreate,
  MailDraft,
  MailMessageSummary,
  MailProviderStatus,
  MailWorkflowRun,
  MemoryNote,
  Mission,
  MissionPlanDetail,
  ModelProvider,
  ModelPricingConfig,
  ModelRoleConfig,
  ModelRoleConfigPatch,
  ModelRouteDecision,
  MissionStatus,
  MissionFeedback,
  MissionFeedbackRating,
  OperatorAssessment,
  OllamaBenchmarkResult,
  OllamaHealth,
  OllamaModelInfo,
  OpenAIProviderStatus,
  OpenAIKeychainStatus,
  OpenAIProviderSettingsPatch,
  OperationsActivitySummary,
  OrchestratorRun,
  PricingAnalysis,
  ProductConcept,
  RecommendationDecision,
  RecommendationFeedback,
  RouteFeedback,
  RouteFeedbackRating,
  ScoringAdjustment,
  RealDataSettings,
  RealDataSettingsPatch,
  SourceReadinessItem,
  TrendItem,
  ToolAccessDecision,
  ToolDefinition,
  ToolExecutionRecord,
  ToolPermission,
  UsageLedgerEntry,
  WebsiteAudit,
  WorkflowTemplate,
  EndToEndWorkflowRun,
} from "./types/mission";
import {
  clearMissionControlStorage,
  loadActivityLog,
  loadBusinessLeads,
  loadMemoryNotes,
  loadMissions,
  loadOperatorAssessments,
  saveActivityLog,
  saveBusinessLeads,
  saveMemoryNotes,
  saveMissions,
  saveOperatorAssessments,
} from "./utils/storage";
import { timestamp } from "./utils/time";
import "./styles/globals.css";

type MissionInput = Omit<Mission, "id" | "createdAt" | "updatedAt" | "status">;
type AppSection = "floor" | "command" | "live" | "agents" | "operations" | "divisions" | "tools" | "learning" | "system";

const terminalStatuses: MissionStatus[] = ["completed", "failed", "rejected"];

function createInitialLog(): ActivityLogEntry[] {
  return [{
    id: crypto.randomUUID(),
    timestamp: timestamp(),
    message: "Mission Control initialized in local desktop mode. External agents are not connected.",
    tone: "info",
  }];
}

function createInitialMemory(): MemoryNote[] {
  return [{
    id: crypto.randomUUID(),
    timestamp: timestamp(),
    content: "Default doctrine: irreversible actions require explicit approval.",
  }];
}

function statusToAgentStatus(status: MissionStatus): AgentStatus {
  if (status === "running") return "running";
  if (status === "needs approval") return "needs approval";
  if (status === "completed") return "completed";
  if (status === "failed") return "failed";
  if (status === "queued" || status === "approved") return "queued";
  if (status === "rejected") return "blocked";
  return "idle";
}

function createLog(message: string, tone: ActivityLogEntry["tone"] = "info"): ActivityLogEntry {
  return {
    id: crypto.randomUUID(),
    timestamp: timestamp(),
    message,
    tone,
  };
}

function mergeById<T extends { id: string }>(incoming: T[], current: T[]): T[] {
  const incomingIds = new Set(incoming.map((item) => item.id));
  return [...incoming, ...current.filter((item) => !incomingIds.has(item.id))];
}

function App() {
  const [missions, setMissions] = useState<Mission[]>(() => loadMissions());
  const [activityLog, setActivityLog] = useState<ActivityLogEntry[]>(() => loadActivityLog(createInitialLog()));
  const [memoryNotes, setMemoryNotes] = useState<MemoryNote[]>(() => loadMemoryNotes(createInitialMemory()));
  const [businessLeads, setBusinessLeads] = useState<BusinessLead[]>(() => loadBusinessLeads());
  const [websiteAudits, setWebsiteAudits] = useState<WebsiteAudit[]>([]);
  const [learningMemory, setLearningMemory] = useState<LearningMemory[]>([]);
  const [trendItems, setTrendItems] = useState<TrendItem[]>([]);
  const [marketOpportunities, setMarketOpportunities] = useState<MarketOpportunity[]>([]);
  const [missionPlan, setMissionPlan] = useState<MissionPlanDetail>();
  const [approvalGates, setApprovalGates] = useState<ApprovalGate[]>([]);
  const [orchestratorRuns, setOrchestratorRuns] = useState<OrchestratorRun[]>([]);
  const [divisions, setDivisions] = useState<Division[]>([]);
  const [runtimeProfiles, setRuntimeProfiles] = useState<AgentRuntimeProfile[]>([]);
  const [modelProviders, setModelProviders] = useState<ModelProvider[]>([]);
  const [modelRoles, setModelRoles] = useState<ModelRoleConfig[]>([]);
  const [routeDecisions, setRouteDecisions] = useState<ModelRouteDecision[]>([]);
  const [agentFeedback, setAgentFeedback] = useState<AgentFeedback[]>([]);
  const [missionFeedback, setMissionFeedback] = useState<MissionFeedback[]>([]);
  const [leadFeedback, setLeadFeedback] = useState<LeadFeedback[]>([]);
  const [recommendationFeedback, setRecommendationFeedback] = useState<RecommendationFeedback[]>([]);
  const [routeFeedback, setRouteFeedback] = useState<RouteFeedback[]>([]);
  const [learningInsights, setLearningInsights] = useState<LearningInsight[]>([]);
  const [scoringAdjustments, setScoringAdjustments] = useState<ScoringAdjustment[]>([]);
  const [agentPerformance, setAgentPerformance] = useState<AgentPerformanceSummary[]>([]);
  const [agentExecutions, setAgentExecutions] = useState<AgentExecutionResult[]>([]);
  const [executionSettings, setExecutionSettings] = useState<ExecutionSettings>();
  const [executionStatus, setExecutionStatus] = useState<ExecutionStatus>();
  const [alfonzoStatus, setAlfonzoStatus] = useState<AlfonzoStatus>();
  const [executionRecommendations, setExecutionRecommendations] = useState<ExecutionOptimizationRecommendation[]>([]);
  const [benchmarkResults, setBenchmarkResults] = useState<OllamaBenchmarkResult[]>([]);
  const [databaseStatus, setDatabaseStatus] = useState<DatabaseStatus>();
  const [integrityCheck, setIntegrityCheck] = useState<IntegrityCheckResponse>();
  const [lastBackup, setLastBackup] = useState<BackupResponse>();
  const [toolDefinitions, setToolDefinitions] = useState<ToolDefinition[]>([]);
  const [toolPermissions, setToolPermissions] = useState<ToolPermission[]>([]);
  const [toolExecutions, setToolExecutions] = useState<ToolExecutionRecord[]>([]);
  const [toolAccessDecisions, setToolAccessDecisions] = useState<ToolAccessDecision[]>([]);
  const [latestCommandResponse, setLatestCommandResponse] = useState<CommandCenterResponse>();
  const [ollamaHealth, setOllamaHealth] = useState<OllamaHealth>();
  const [ollamaModels, setOllamaModels] = useState<OllamaModelInfo[]>([]);
  const [openAIStatus, setOpenAIStatus] = useState<OpenAIProviderStatus>();
  const [costSettings, setCostSettings] = useState<CostGovernanceSettings>();
  const [costSummary, setCostSummary] = useState<CostSummary>();
  const [usageLedger, setUsageLedger] = useState<UsageLedgerEntry[]>([]);
  const [openAIModelConfigs, setOpenAIModelConfigs] = useState<ModelPricingConfig[]>([]);
  const [realDataSettings, setRealDataSettings] = useState<RealDataSettings>();
  const [liveOperationsSettings, setLiveOperationsSettings] = useState<LiveOperationsSettings>();
  const [liveOperationsStatus, setLiveOperationsStatus] = useState<LiveOperationsStatus>();
  const [liveRunCostPreview, setLiveRunCostPreview] = useState<LiveRunCostPreview>();
  const [alfonzoLiveTestResult, setAlfonzoLiveTestResult] = useState<LiveAlfonzoTestResult>();
  const [sourceReadiness, setSourceReadiness] = useState<SourceReadinessItem[]>([]);
  const [operationsActivitySummary, setOperationsActivitySummary] = useState<OperationsActivitySummary>();
  const [agentWorkspaces, setAgentWorkspaces] = useState<AgentWorkspace[]>([]);
  const [agentWorkspaceEvents, setAgentWorkspaceEvents] = useState<AgentWorkspaceEvent[]>([]);
  const [agentArtifacts, setAgentArtifacts] = useState<AgentArtifact[]>([]);
  const [workflowTemplates, setWorkflowTemplates] = useState<WorkflowTemplate[]>([]);
  const [workflowRuns, setWorkflowRuns] = useState<EndToEndWorkflowRun[]>([]);
  const [openAIKeychainStatus, setOpenAIKeychainStatus] = useState<OpenAIKeychainStatus>();
  const [autonomousRunState, setAutonomousRunState] = useState<AutonomousRunState>();
  const [autonomousCycles, setAutonomousCycles] = useState<AutonomousRunCycle[]>([]);
  const [autonomousRoutines, setAutonomousRoutines] = useState<AutonomousRoutine[]>([]);
  const [mailProviderStatus, setMailProviderStatus] = useState<MailProviderStatus>();
  const [mailMessages, setMailMessages] = useState<MailMessageSummary[]>([]);
  const [mailDrafts, setMailDrafts] = useState<MailDraft[]>([]);
  const [adminTasks, setAdminTasks] = useState<AdminTask[]>([]);
  const [mailWorkflowRuns, setMailWorkflowRuns] = useState<MailWorkflowRun[]>([]);
  const [ecommerceIdeas, setEcommerceIdeas] = useState<EcommerceProductIdea[]>([]);
  const [ecommerceNiches, setEcommerceNiches] = useState<EcommerceNiche[]>([]);
  const [productConcepts, setProductConcepts] = useState<ProductConcept[]>([]);
  const [listingDrafts, setListingDrafts] = useState<ListingDraft[]>([]);
  const [pricingAnalyses, setPricingAnalyses] = useState<PricingAnalysis[]>([]);
  const [ipRiskReviews, setIpRiskReviews] = useState<IPRiskReview[]>([]);
  const [ecommerceFeedback, setEcommerceFeedback] = useState<EcommerceFeedback[]>([]);
  const [ecommerceWorkflowRuns, setEcommerceWorkflowRuns] = useState<EcommerceWorkflowRun[]>([]);
  const [operatorAssessments, setOperatorAssessments] = useState<OperatorAssessment[]>(() =>
    loadOperatorAssessments(),
  );
  const [backendHealth, setBackendHealth] = useState<ServiceHealth>({
    id: "local-agent-backend",
    label: "Local Agent Backend",
    status: "disconnected",
    detail: "Backend health has not been confirmed",
  });
  const [selectedMissionId, setSelectedMissionId] = useState<string>();
  const [currentTime, setCurrentTime] = useState(new Date());
  const [activeSection, setActiveSection] = useState<AppSection>("floor");
  const [globalCommand, setGlobalCommand] = useState("");
  const [commandFloorVersion, setCommandFloorVersion] = useState<"3d" | "prototype" | "v2" | "classic">("3d");
  const runtimeRefreshRef = useRef<Promise<void> | null>(null);

  const latestAssessment = operatorAssessments[0];
  const latestExecution = agentExecutions[0];
  const alfonzoProfile = runtimeProfiles.find((profile) => profile.agentName === "Alfonzo - Boss Agent");
  const systemStatus = useMemo(
    () => {
      const providersById = new Map(modelProviders.map((provider) => [provider.id, provider]));
      return getIntegrationHealth().map((service) => {
        if (service.id === "local-agent-backend") return backendHealth;
        if (service.id === "ollama") {
          const provider = providersById.get("ollama-local");
          return provider ? { ...service, status: provider.status, detail: provider.notes } : service;
        }
        if (service.id === "codex") {
          const provider = providersById.get("codex-cli");
          return provider ? { ...service, status: provider.status, detail: provider.notes } : service;
        }
        if (service.id === "n8n") {
          const provider = providersById.get("n8n-workflows");
          return provider ? { ...service, status: provider.status, detail: provider.notes } : service;
        }
        if (service.id === "openclaw") {
          const provider = providersById.get("openclaw-control");
          return provider ? { ...service, status: provider.status, detail: provider.notes } : service;
        }
        return service;
      });
    },
    [backendHealth, modelProviders],
  );
  const alfonzoStatusLabel = alfonzoStatus
    ? `Alfonzo status: ${alfonzoStatus.currentExecutionMode === "real_model" ? "Real Model Online" : "Fallback Mode"} / ${alfonzoStatus.selectedProvider} / ${alfonzoStatus.selectedModel}${alfonzoStatus.lastExecutionDurationMs ? ` / ${alfonzoStatus.lastExecutionDurationMs}ms` : ""}`
    : `Mode: ${executionSettings?.mode ?? "balanced"} / Runtime target: ${alfonzoProfile?.preferredModelProvider ?? "deterministic-local"} / ${alfonzoProfile?.preferredModel ?? "local rules"}`;
  const alfonzoRouteDetail =
    executionStatus?.warnings[0]
    ?? alfonzoStatus?.fallbackReason
    ?? alfonzoStatus?.settingInfluence
    ?? alfonzoStatus?.routeReason
    ?? latestAssessment?.routeReason
    ?? "No execution recorded yet. Use Test Alfonzo or submit a command.";

  useEffect(() => {
    const interval = window.setInterval(() => setCurrentTime(new Date()), 1000);
    return () => window.clearInterval(interval);
  }, []);

  useEffect(() => {
    saveMissions(missions);
  }, [missions]);

  useEffect(() => {
    saveActivityLog(activityLog);
  }, [activityLog]);

  useEffect(() => {
    saveMemoryNotes(memoryNotes);
  }, [memoryNotes]);

  useEffect(() => {
    saveBusinessLeads(businessLeads);
  }, [businessLeads]);

  useEffect(() => {
    saveOperatorAssessments(operatorAssessments);
  }, [operatorAssessments]);

  useEffect(() => {
    refreshRuntimeLayer();
  }, []);

  const agents = useMemo<Agent[]>(() => {
    return seedAgents.map((agent) => {
      const relevantMissions = missions
        .filter((mission) => mission.assignedAgentId === agent.id)
        .sort((a, b) => new Date(b.updatedAt).getTime() - new Date(a.updatedAt).getTime());
      const activeMission = relevantMissions.find((mission) => !terminalStatuses.includes(mission.status));
      const latestMission = relevantMissions[0];

      return {
        ...agent,
        status: activeMission ? statusToAgentStatus(activeMission.status) : "idle",
        currentMission: activeMission?.title,
        lastActivity: latestMission?.updatedAt ?? agent.lastActivity,
      };
    });
  }, [missions]);

  const activeMissions = missions.filter((mission) => !terminalStatuses.includes(mission.status)).length;
  const approvalCount = missions.filter(
    (mission) => mission.requiresApproval || mission.status === "needs approval",
  ).length;
  const runningCount = missions.filter((mission) => mission.status === "running").length;

  function addMission(input: MissionInput, source = "Manual tasking") {
    const now = timestamp();
    const mission: Mission = {
      ...input,
      id: crypto.randomUUID(),
      status: input.requiresApproval ? "needs approval" : "queued",
      createdAt: now,
      updatedAt: now,
    };
    const agent = agents.find((candidate) => candidate.id === mission.assignedAgentId);

    setMissions((current) => [mission, ...current]);
    setSelectedMissionId(mission.id);
    setActivityLog((current) => [
      createLog(`${source}: "${mission.title}" assigned to ${agent?.name ?? "unknown agent"}.`, "success"),
      ...current,
    ]);
  }

  function updateMissionStatus(missionId: string, status: MissionStatus) {
    const now = timestamp();
    const mission = missions.find((candidate) => candidate.id === missionId);
    if (!mission) return;

    setMissions((current) =>
      current.map((candidate) =>
        candidate.id === missionId
          ? {
              ...candidate,
              status,
              updatedAt: now,
            }
          : candidate,
      ),
    );
    setActivityLog((current) => [
      createLog(`Mission "${mission.title}" moved to ${status}.`, status === "failed" ? "danger" : "info"),
      ...current,
    ]);
  }

  function deleteMission(missionId: string) {
    const mission = missions.find((candidate) => candidate.id === missionId);
    if (!mission) return;

    setMissions((current) => current.filter((candidate) => candidate.id !== missionId));
    setSelectedMissionId((current) => (current === missionId ? undefined : current));
    setActivityLog((current) => [createLog(`Mission "${mission.title}" deleted from local queue.`, "warning"), ...current]);
  }

  function addMemoryNote(content: string) {
    setMemoryNotes((current) => [
      {
        id: crypto.randomUUID(),
        timestamp: timestamp(),
        content,
      },
      ...current,
    ]);
    setActivityLog((current) => [createLog("Memory note added to local decisions.", "success"), ...current]);
  }

  function handleAssessment(assessment: OperatorAssessment) {
    setOperatorAssessments((current) => [assessment, ...current]);
    setActivityLog((current) => [
      createLog(
        `Alfonzo assessed command: "${assessment.command}" via ${(assessment.executionMode ?? "deterministic_fallback").replace(/_/g, " ")}.`,
        "info",
      ),
      ...current,
    ]);
  }

  async function submitOperatorCommand(command: string) {
    try {
      const assessment = await assessBossAgentCommand(command);
      handleAssessment(assessment);
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "connected",
        detail: "FastAPI backend responded on 127.0.0.1:8765",
      });
      await refreshRuntimeLayer();
    } catch {
      const fallback = assessOperatorCommand({
        userCommand: command,
        currentMissions: missions,
        currentAgents: agents,
        memoryNotes,
        systemStatus,
      });
      handleAssessment(fallback);
      setActivityLog((current) => [
        createLog("Backend Boss Agent assessment failed. Browser-local deterministic triage was used.", "warning"),
        ...current,
      ]);
    }
  }

  async function submitUnifiedCommand(command: string) {
    try {
      const response = await submitCommandCenterCommand(command);
      setLatestCommandResponse(response);
      handleAssessment(response.assessment);
      if (response.missionPlan) {
        setMissionPlan(response.missionPlan);
        setActiveSection("command");
      }
      await refreshRuntimeLayer();
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "connected",
        detail: "FastAPI backend responded on 127.0.0.1:8765",
      });
      setActivityLog((current) => [
        createLog(
          `Alfonzo routed command to ${response.classification.detectedDivision}: ${response.classification.recommendedWorkflow}.`,
          response.classification.canRunNow ? "success" : "warning",
        ),
        ...response.timeline.map((event) => createLog(`[Command Center] ${event}`, "info")),
        ...current,
      ]);
    } catch {
      await submitOperatorCommand(command);
      setActivityLog((current) => [
        createLog("Unified Command Center backend route failed. Alfonzo browser-local fallback handled the command.", "warning"),
        ...current,
      ]);
    }
  }

  async function submitGlobalCommand(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const command = globalCommand.trim();
    if (!command) return;
    await submitUnifiedCommand(command);
    setGlobalCommand("");
    setActiveSection("command");
  }

  async function testAlfonzo() {
    try {
      const execution = await executeAgent({
        agentName: "Alfonzo - Boss Agent",
        division: "Command",
        taskType: "health_check",
        prompt: "State the highest-signal next action for Mission Control in one short paragraph. Be direct.",
        riskLevel: "low",
        requiredCapabilities: ["reasoning"],
        context: { mode: "test" },
      });
      setAgentExecutions((current) => mergeById([execution], current));
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(
          `Test Alfonzo executed via ${execution.selectedProvider}/${execution.selectedModel} in ${execution.executionMode.replace(/_/g, " ")} mode.`,
          execution.executionMode === "real_model" ? "success" : "warning",
        ),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Test Alfonzo failed because the backend is offline.", "warning"), ...current]);
    }
  }

  function addSuggestedMission(assessment: OperatorAssessment) {
    addMission(assessment.suggestedMission, "Alfonzo suggestion");
  }

  function createLocalBusinessScanMission() {
    const now = timestamp();
    const workflowMissions: MissionInput[] = [
      {
        title: "Scout local businesses for web and social opportunities",
        description: "Find local businesses that may need social media marketing, web design, local SEO, automation, or web services.",
        priority: "high",
        assignedAgentId: "local-business-scout",
        category: "local_business",
        requiresApproval: false,
      },
      {
        title: "Audit lead websites for conversion and SEO weaknesses",
        description: "Review sample lead websites for outdated design, missing calls to action, weak mobile experience, poor SEO basics, and unclear services.",
        priority: "medium",
        assignedAgentId: "web-audit",
        category: "local_business",
        requiresApproval: false,
      },
      {
        title: "Audit public social presence for lead quality",
        description: "Review public social signals for posting consistency, branding quality, engagement weakness, missing platforms, and poor content strategy.",
        priority: "medium",
        assignedAgentId: "social-audit",
        category: "local_business",
        requiresApproval: false,
      },
      {
        title: "Convert weaknesses into service offers",
        description: "Create practical offers such as website refresh, social media package, local SEO package, automation package, review funnel, or lead capture funnel.",
        priority: "medium",
        assignedAgentId: "offer-strategy",
        category: "local_business",
        requiresApproval: false,
      },
      {
        title: "Draft personalized outreach for qualified leads",
        description: "Draft email or DM outreach only. Do not send, schedule, or queue external messages without explicit approval.",
        priority: "medium",
        assignedAgentId: "outreach",
        category: "local_business",
        requiresApproval: false,
      },
      {
        title: "Approval gate before Mail Agent sends outreach",
        description: "Human approval is required before Mail Agent sends any email or message to a lead.",
        priority: "critical",
        assignedAgentId: "mail",
        category: "local_business",
        requiresApproval: true,
      },
    ];

    workflowMissions.forEach((mission) => addMission(mission, "Alfonzo workflow"));
    setBusinessLeads((current) => {
      if (current.length > 0) return current;
      return createSampleBusinessLeads(now);
    });
    setActivityLog((current) => [
      createLog("Local Business Opportunity Scanner staged sample leads for local review.", "success"),
      ...current,
    ]);
  }

  async function testBackendHealth() {
    try {
      const connected = await checkBackendHealth();
      if (connected) {
        await refreshRuntimeLayer();
      }
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: connected ? "connected" : "disconnected",
        detail: connected ? "FastAPI backend responded on 127.0.0.1:8765" : "Backend returned an unexpected status",
      });
      setActivityLog((current) => [
        createLog(
          connected ? "Local backend health check passed." : "Local backend health check returned an unexpected status.",
          connected ? "success" : "warning",
        ),
        ...current,
      ]);
    } catch {
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "disconnected",
        detail: "FastAPI backend is offline or unreachable at 127.0.0.1:8765",
      });
      setActivityLog((current) => [
        createLog("Local backend health check failed. Frontend remains in local-only mode.", "warning"),
        ...current,
      ]);
    }
  }

  async function refreshRuntimeLayer() {
    if (runtimeRefreshRef.current) {
      return runtimeRefreshRef.current;
    }
    const refreshPromise = (async () => {
    try {
      const [
        divisionData,
        profileData,
        providerData,
        modelRoleData,
        decisionData,
        executionData,
        ollamaHealthData,
        ollamaModelData,
        agentFeedbackData,
        missionFeedbackData,
        leadFeedbackData,
        recommendationFeedbackData,
        routeFeedbackData,
        insightsData,
        adjustmentsData,
        performanceData,
        executionSettingsData,
        executionStatusData,
        alfonzoStatusData,
        databaseStatusData,
        integrityCheckData,
        toolData,
        permissionData,
        toolExecutionData,
        accessDecisionData,
        openAIStatusData,
        openAIModelConfigData,
        costSettingsData,
        costSummaryData,
        costUsageData,
        realDataSettingsData,
        liveSettingsData,
        liveStatusData,
        sourceReadinessData,
        operationsSummaryData,
        openAIKeychainData,
        agentWorkspaceData,
        agentWorkspaceEventData,
        agentArtifactData,
        workflowTemplateData,
        workflowRunData,
        autonomousRunStateData,
        autonomousCycleData,
        autonomousRoutineData,
        mailProviderData,
        mailMessageData,
        mailDraftData,
        adminTaskData,
        ecommerceIdeaData,
        ecommerceNicheData,
        productConceptData,
        listingDraftData,
        pricingAnalysisData,
        ipRiskReviewData,
        ecommerceFeedbackData,
      ] = await Promise.all([
        fetchDivisions(),
        fetchAgentRuntimeProfiles(),
        fetchModelProviders(),
        fetchModelRoleConfigs(),
        fetchModelRouteDecisions(),
        fetchAgentExecutions(),
        fetchOllamaHealth().catch(
          (): OllamaHealth => ({
            status: "disconnected",
            baseUrl: "http://localhost:11434",
            available: false,
            models: [],
            detail: "Ollama is offline or unreachable.",
          }),
        ),
        fetchOllamaModels().catch(() => []),
        fetchAgentFeedback(),
        fetchMissionFeedback(),
        fetchLeadFeedback(),
        fetchRecommendationFeedback(),
        fetchRouteFeedback(),
        fetchLearningInsights(),
        fetchScoringAdjustments(),
        fetchAgentPerformance(),
        fetchExecutionSettings(),
        fetchExecutionStatus(),
        fetchAlfonzoStatus(),
        getDatabaseStatus(),
        runIntegrityCheck(),
        fetchTools(),
        fetchToolPermissions(),
        fetchToolExecutions(),
        fetchToolAccessDecisions(),
        fetchOpenAIProviderStatus(),
        fetchOpenAIModelsConfig(),
        fetchCostSettings(),
        fetchCostSummary(),
        fetchCostUsage(),
        fetchRealDataSettings(),
        fetchLiveOperationsSettings(),
        fetchLiveOperationsStatus(),
        fetchSourceReadiness(),
        fetchOperationsActivitySummary(),
        fetchOpenAIKeychainStatus(),
        fetchAgentWorkspaces(),
        fetchAllAgentWorkspaceEvents(),
        fetchAgentArtifacts(),
        fetchWorkflowTemplates(),
        fetchWorkflowRuns(),
        fetchAutonomousRunState(),
        fetchAutonomousCycles(),
        fetchAutonomousRoutines(),
        fetchMailProviderStatus(),
        fetchMailMessages(),
        fetchMailDrafts(),
        fetchAdminTasks(),
        fetchEcommerceIdeas(),
        fetchEcommerceNiches(),
        fetchProductConcepts(),
        fetchListingDrafts(),
        fetchPricingAnalyses(),
        fetchIPRiskReviews(),
        fetchEcommerceFeedback(),
      ]);
      setDivisions(divisionData);
      setRuntimeProfiles(profileData);
      setModelProviders(providerData);
      setModelRoles(modelRoleData);
      setRouteDecisions(decisionData);
      setAgentExecutions(executionData);
      setOllamaHealth(ollamaHealthData);
      setOllamaModels(ollamaModelData);
      setAgentFeedback(agentFeedbackData);
      setMissionFeedback(missionFeedbackData);
      setLeadFeedback(leadFeedbackData);
      setRecommendationFeedback(recommendationFeedbackData);
      setRouteFeedback(routeFeedbackData);
      setLearningInsights(insightsData);
      setScoringAdjustments(adjustmentsData);
      setAgentPerformance(performanceData);
      setExecutionSettings(executionSettingsData);
      setExecutionStatus(executionStatusData);
      setAlfonzoStatus(alfonzoStatusData);
      setDatabaseStatus(databaseStatusData);
      setIntegrityCheck(integrityCheckData);
      setLastBackup(databaseStatusData.lastBackup);
      setToolDefinitions(toolData);
      setToolPermissions(permissionData);
      setToolExecutions(toolExecutionData);
      setToolAccessDecisions(accessDecisionData);
      setOpenAIStatus(openAIStatusData);
      setOpenAIModelConfigs(openAIModelConfigData);
      setCostSettings(costSettingsData);
      setCostSummary(costSummaryData);
      setUsageLedger(costUsageData);
      setRealDataSettings(realDataSettingsData);
      setLiveOperationsSettings(liveSettingsData);
      setLiveOperationsStatus(liveStatusData);
      setSourceReadiness(sourceReadinessData);
      setOperationsActivitySummary(operationsSummaryData);
      setOpenAIKeychainStatus(openAIKeychainData);
      setAgentWorkspaces(agentWorkspaceData);
      setAgentWorkspaceEvents(agentWorkspaceEventData);
      setAgentArtifacts(agentArtifactData);
      setWorkflowTemplates(workflowTemplateData);
      setWorkflowRuns(workflowRunData);
      setAutonomousRunState(autonomousRunStateData);
      setAutonomousCycles(autonomousCycleData);
      setAutonomousRoutines(autonomousRoutineData);
      setMailProviderStatus(mailProviderData);
      setMailMessages(mailMessageData);
      setMailDrafts(mailDraftData);
      setAdminTasks(adminTaskData);
      setEcommerceIdeas(ecommerceIdeaData);
      setEcommerceNiches(ecommerceNicheData);
      setProductConcepts(productConceptData);
      setListingDrafts(listingDraftData);
      setPricingAnalyses(pricingAnalysisData);
      setIpRiskReviews(ipRiskReviewData);
      setEcommerceFeedback(ecommerceFeedbackData);
    } catch {
      // Backend-offline fallback: leave runtime panels empty and keep the rest of the app usable.
    } finally {
      runtimeRefreshRef.current = null;
    }
    })();
    runtimeRefreshRef.current = refreshPromise;
    return refreshPromise;
  }

  async function triggerBackendBusinessScan() {
    try {
      const workflowRun = await runBackendLocalBusinessScan();
      const backendLeads = await fetchBackendLeads();
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "connected",
        detail: "FastAPI backend responded on 127.0.0.1:8765",
      });
      setBusinessLeads((current) => {
        const currentIds = new Set(current.map((lead) => lead.id));
        const newLeads = backendLeads.filter((lead) => !currentIds.has(lead.id));
        return [...newLeads, ...current];
      });
      setActivityLog((current) => [
        ...workflowRun.logs.map((log) => ({ ...log, message: `[Backend] ${log.message}` })),
        createLog(`Backend workflow "${workflowRun.workflowName}" completed with placeholder leads.`, "success"),
        ...current,
      ]);
    } catch {
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "disconnected",
        detail: "FastAPI backend is offline or unreachable at 127.0.0.1:8765",
      });
      setActivityLog((current) => [
        createLog("Backend local business scan could not run. Start the backend or use the local sample scan.", "warning"),
        ...current,
      ]);
    }
  }

  async function runMarketTrendsScan() {
    try {
      const researchRun = await runBackendMarketTrendsScan();
      const [trends, opportunities] = await Promise.all([fetchBackendTrends(), fetchBackendOpportunities()]);
      setTrendItems(trends);
      setMarketOpportunities(opportunities);
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "connected",
        detail: "FastAPI backend responded on 127.0.0.1:8765",
      });
      setActivityLog((current) => [
        ...researchRun.logs.map((log) => ({ ...log, message: `[Backend] ${log.message}` })),
        createLog("Market Trends Agent scan completed. Opportunities are research-only.", "success"),
        ...current,
      ]);
    } catch {
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "disconnected",
        detail: "FastAPI backend is offline or unreachable at 127.0.0.1:8765",
      });
      setActivityLog((current) => [
        createLog("Market Trends scan could not run because the backend is offline.", "warning"),
        ...current,
      ]);
    }
  }

  async function generateMissionsFromOpportunities() {
    try {
      const backendMissions = await generateBackendMissionsFromOpportunities();
      setMissions((current) => {
        const currentIds = new Set(current.map((mission) => mission.id));
        return [...backendMissions.filter((mission) => !currentIds.has(mission.id)), ...current];
      });
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "connected",
        detail: "FastAPI backend responded on 127.0.0.1:8765",
      });
      setActivityLog((current) => [
        createLog(
          `Boss Agent reviewed opportunities and generated ${backendMissions.length} research-only missions.`,
          "success",
        ),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [
        createLog("Could not generate missions from opportunities because the backend is offline.", "warning"),
        ...current,
      ]);
    }
  }

  async function runLocalBusinessScout() {
    try {
      const scoutTask = await runBackendLocalBusinessScout({
        niche: "web services and social media marketing",
        location: "local market",
        sourceMode: "placeholder",
      });
      const backendLeads = await fetchBackendLeads();
      setBusinessLeads((current) => {
        const currentIds = new Set(current.map((lead) => lead.id));
        return [...backendLeads.filter((lead) => !currentIds.has(lead.id)), ...current];
      });
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "connected",
        detail: "FastAPI backend responded on 127.0.0.1:8765",
      });
      setActivityLog((current) => [
        ...scoutTask.logs.map((log) => ({ ...log, message: `[Backend] ${log.message}` })),
        createLog("Local Business Scout research task completed with placeholder leads.", "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [
        createLog("Local Business Scout backend workflow could not run. Existing local lead scanner remains available.", "warning"),
        ...current,
      ]);
    }
  }

  async function runFloridaScan(city: "all" | "Jacksonville" | "Tallahassee" | "Orlando" | "Tampa") {
    try {
      const workflowRun = await runFloridaBusinessIntelligenceScan({
        city,
        maxLeads: 8,
        mode: "placeholder",
      });
      const [backendLeads, audits, memories] = await Promise.all([
        fetchBackendLeads(),
        fetchWebsiteAudits(),
        fetchLearningMemory(),
      ]);
      setBusinessLeads((current) => mergeById(backendLeads, current));
      setWebsiteAudits(audits);
      setLearningMemory(memories);
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "connected",
        detail: "FastAPI backend responded on 127.0.0.1:8765",
      });
      setActivityLog((current) => [
        ...workflowRun.logs.map((log) => ({ ...log, message: `[Backend] ${log.message}` })),
        createLog("Florida Business Intelligence scan completed. Outreach remains blocked pending approval.", "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [
        createLog("Florida Business Intelligence scan could not run because the backend is offline.", "warning"),
        ...current,
      ]);
    }
  }

  async function refreshBackendLeadData(message: string) {
    const [backendLeads, audits, memories] = await Promise.all([
      fetchBackendLeads(),
      fetchWebsiteAudits(),
      fetchLearningMemory(),
    ]);
    setBusinessLeads((current) => mergeById(backendLeads, current));
    setWebsiteAudits(audits);
    setLearningMemory(memories);
    setActivityLog((current) => [createLog(message, "success"), ...current]);
  }

  async function runLeadAction(leadId: string, action: "presence" | "website" | "noWebsite" | "offer" | "draft") {
    try {
      if (action === "presence") await runDigitalPresenceAudit(leadId);
      if (action === "website") await runWebsiteAudit(leadId);
      if (action === "noWebsite") await runNoWebsiteOpportunity(leadId);
      if (action === "offer") await generateLeadOffer(leadId);
      if (action === "draft") await draftLeadOutreach(leadId);
      await refreshBackendLeadData(`Lead ${action} action completed locally through backend.`);
    } catch {
      setActivityLog((current) => [
        createLog(`Lead ${action} action could not run. Backend may be offline.`, "warning"),
        ...current,
      ]);
    }
  }

  async function recordOutcome(leadId: string, outcomeType: "approved" | "rejected" | "archived") {
    try {
      await recordLeadOutcome(leadId, {
        outcomeType,
        status: outcomeType === "archived" ? "archived" : outcomeType === "approved" ? "approved_to_contact" : "rejected",
        notes: `User marked lead outcome as ${outcomeType}.`,
      });
      await refreshBackendLeadData(`Lead outcome recorded: ${outcomeType}.`);
    } catch {
      setActivityLog((current) => [createLog("Could not record lead outcome because backend is offline.", "warning"), ...current]);
    }
  }

  async function summarizeLearning() {
    try {
      const memories = await summarizeLearningLessons();
      setLearningMemory((current) => mergeById(memories, current));
      setActivityLog((current) => [createLog("Learning Memory Engine summarized current Florida patterns.", "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Learning summary could not run because backend is offline.", "warning"), ...current]);
    }
  }

  async function submitLeadLearningFeedback(leadId: string, feedbackType: LeadFeedbackType) {
    try {
      await submitLeadFeedback({
        leadId,
        feedbackType,
        notes: `User marked lead as ${feedbackType.replace(/_/g, " ")}.`,
      });
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Lead feedback recorded: ${feedbackType.replace(/_/g, " ")}.`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Lead feedback could not be recorded because the backend is offline.", "warning"), ...current]);
    }
  }

  async function submitMissionLearningFeedback(missionPlanId: string, rating: MissionFeedbackRating) {
    try {
      await submitMissionFeedback({
        missionPlanId,
        rating,
        feedbackText: `User rated mission plan as ${rating.replace(/_/g, " ")}.`,
      });
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Mission feedback recorded: ${rating.replace(/_/g, " ")}.`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Mission feedback could not be recorded because the backend is offline.", "warning"), ...current]);
    }
  }

  async function submitAgentLearningFeedback(
    step: MissionPlanDetail["steps"][number],
    rating: AgentFeedbackRating,
  ) {
    try {
      await submitAgentFeedback({
        agentName: step.assignedAgent,
        division: step.division,
        missionPlanId: step.missionPlanId,
        missionStepId: step.id,
        rating,
        feedbackText: `User rated step output as ${rating.replace(/_/g, " ")}.`,
      });
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Agent feedback recorded for ${step.assignedAgent}: ${rating.replace(/_/g, " ")}.`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Agent feedback could not be recorded because the backend is offline.", "warning"), ...current]);
    }
  }

  async function submitRecommendationLearningFeedback(recommendationText: string, decision: RecommendationDecision) {
    try {
      await submitRecommendationFeedback({
        relatedMissionPlanId: missionPlan?.id,
        recommendationText,
        userDecision: decision,
        reason: `User marked recommendation as ${decision}.`,
      });
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Boss Agent recommendation feedback recorded: ${decision}.`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [
        createLog("Recommendation feedback could not be recorded because the backend is offline.", "warning"),
        ...current,
      ]);
    }
  }

  async function submitRouteLearningFeedback(decision: ModelRouteDecision, rating: RouteFeedbackRating) {
    try {
      await submitRouteFeedback({
        routeDecisionId: decision.id,
        agentName: decision.agentName,
        selectedProvider: decision.selectedProvider,
        selectedModel: decision.selectedModel,
        taskType: decision.taskType,
        rating,
        notes: `User rated model route as ${rating.replace(/_/g, " ")}.`,
      });
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Model route feedback recorded for ${decision.agentName}: ${rating.replace(/_/g, " ")}.`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Route feedback could not be recorded because the backend is offline.", "warning"), ...current]);
    }
  }

  async function generateInsights() {
    try {
      const insights = await generateLearningInsights();
      setLearningInsights(insights);
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Learning Memory Engine generated ${insights.length} practical insights.`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Learning insights could not be generated because the backend is offline.", "warning"), ...current]);
    }
  }

  async function recalculateScoring() {
    try {
      const adjustments = await recalculateScoringAdjustments();
      setScoringAdjustments(adjustments);
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Opportunity scoring adjustments recalculated: ${adjustments.length} active/pending factors.`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Scoring adjustments could not be recalculated because the backend is offline.", "warning"), ...current]);
    }
  }

  async function recalculatePerformance() {
    try {
      const summaries = await recalculateAgentPerformance();
      setAgentPerformance(summaries);
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Agent performance summaries recalculated for ${summaries.length} agents.`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Agent performance could not be recalculated because the backend is offline.", "warning"), ...current]);
    }
  }

  async function refreshOllamaRuntime() {
    await refreshRuntimeLayer();
    setActivityLog((current) => [createLog("Ollama runtime health refreshed.", "info"), ...current]);
  }

  async function testOllamaRuntime() {
    try {
      const response = await generateWithOllama({
        prompt: "Reply with one sentence confirming local model execution.",
        model: ollamaModels[0]?.name,
      });
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Ollama test succeeded with ${response.model}.`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Ollama test failed. Backend fell back or Ollama is offline.", "warning"), ...current]);
    }
  }

  async function updateExecutionSettings(patch: ExecutionSettingsPatch) {
    try {
      const settings = await patchExecutionSettings(patch);
      setExecutionSettings(settings);
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Execution settings updated. Mode: ${settings.mode.replace(/_/g, " ")}.`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Execution settings could not be updated because the backend is offline.", "warning"), ...current]);
    }
  }

  async function updateCostGovernance(patch: CostGovernanceSettingsPatch) {
    try {
      const settings = await patchCostSettings(patch);
      setCostSettings(settings);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog("Cost governance settings updated.", "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Cost governance settings could not be updated.", "warning"), ...current]);
    }
  }

  async function updateOpenAISettings(patch: OpenAIProviderSettingsPatch) {
    try {
      await patchOpenAIProviderSettings(patch);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog("OpenAI provider settings updated. API key remains environment-only.", "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("OpenAI provider settings could not be updated.", "warning"), ...current]);
    }
  }

  async function updateModelRole(roleId: string, patch: ModelRoleConfigPatch) {
    try {
      const role = await patchModelRoleConfig(roleId, patch);
      setModelRoles((current) => current.map((item) => (item.id === role.id ? role : item)));
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Model role updated: ${role.roleName.replace(/_/g, " ")}.`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Model role mapping could not be updated.", "warning"), ...current]);
    }
  }

  async function updateRealDataMode(patch: RealDataSettingsPatch) {
    try {
      const settings = await patchRealDataSettings(patch);
      setRealDataSettings(settings);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Real Data Mode updated: ${settings.mode.replace(/_/g, " ")}.`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Real Data Mode could not be updated.", "warning"), ...current]);
    }
  }

  async function updateLiveOperations(patch: LiveOperationsSettingsPatch) {
    try {
      const settings = await patchLiveOperationsSettings(patch);
      setLiveOperationsSettings(settings);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Live Operations updated: ${settings.mode.replace(/_/g, " ")}.`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Live Operations settings could not be updated.", "warning"), ...current]);
    }
  }

  async function enableGuidedLive() {
    try {
      const status = await enableGuidedLiveOperations();
      setLiveOperationsStatus(status);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog("Guided Live mode enabled. Alfonzo is configured for OpenAI when a key and cost budget are available.", "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Guided Live setup failed. Check backend status and OpenAI configuration.", "warning"), ...current]);
    }
  }

  async function enableLivePilot() {
    try {
      const status = await enableLivePilotOperations();
      setLiveOperationsStatus(status);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog("Live Pilot enabled. OpenAI is reserved for Alfonzo and capped by low-cost budgets.", "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Live Pilot setup failed. Check backend status and OpenAI configuration.", "warning"), ...current]);
    }
  }

  async function previewLowCostLiveRun() {
    try {
      const preview = await previewLiveRunCost({
        selectedRoutines: autonomousRoutines.filter((routine) => routine.enabled).map((routine) => routine.name),
        mode: "live_pilot",
      });
      setLiveRunCostPreview(preview);
      setActivityLog((current) => [createLog(`Live Pilot cost preview: ${preview.projectedCloudCalls} cloud call(s), ${preview.willRun ? "within limits" : "blocked"}.`, preview.willRun ? "info" : "warning"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Live Pilot cost preview failed because the backend is offline or not ready.", "warning"), ...current]);
    }
  }

  async function runLowCostLivePilot() {
    try {
      await enableLivePilot();
      const preview = await previewLiveRunCost({
        selectedRoutines: autonomousRoutines.filter((routine) => routine.enabled).map((routine) => routine.name),
        mode: "live_pilot",
      });
      setLiveRunCostPreview(preview);
      if (!preview.willRun) {
        setActivityLog((current) => [createLog(`Live Pilot run blocked: ${preview.blockers.join(" ") || "cost/setup limits require attention."}`, "warning"), ...current]);
        return;
      }
      await runAutonomousMode();
    } catch {
      setActivityLog((current) => [createLog("Low-Cost Live Pilot could not start.", "warning"), ...current]);
    }
  }

  async function testAlfonzoLiveCall() {
    try {
      const result = await testAlfonzoLive();
      setAlfonzoLiveTestResult(result);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Alfonzo live test: ${result.message}`, result.status.includes("blocked") ? "warning" : "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Alfonzo live test failed before a provider response was returned.", "warning"), ...current]);
    }
  }

  async function startLocalBusinessServicePipeline(input: { goal: string; city: "Jacksonville" | "Tallahassee" | "Orlando" | "Tampa" | "all"; category?: string }) {
    try {
      const run = await startWorkflowTemplate("local-business-service-pipeline", {
        goal: input.goal,
        city: input.city,
        category: input.category,
        maxLeads: 1,
        mode: "placeholder",
      });
      setWorkflowRuns((current) => [run, ...current.filter((item) => item.id !== run.id)]);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Workflow started: ${run.summary}`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Local Business Service Pipeline could not start.", "warning"), ...current]);
    }
  }

  async function updateArtifactReview(artifactId: string, action: "review" | "approve" | "reject") {
    try {
      const updated = action === "review"
        ? await reviewAgentArtifact(artifactId)
        : action === "approve"
          ? await approveAgentArtifact(artifactId)
          : await rejectAgentArtifact(artifactId);
      setAgentArtifacts((current) => current.map((artifact) => artifact.id === updated.id ? updated : artifact));
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Artifact ${action} recorded: ${updated.title}.`, action === "reject" ? "warning" : "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog(`Artifact ${action} failed.`, "warning"), ...current]);
    }
  }

  async function pauseLiveMode() {
    try {
      const settings = await pauseLiveOperations();
      setLiveOperationsSettings(settings);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog("Live Operations paused.", "warning"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Live Operations could not be paused.", "warning"), ...current]);
    }
  }

  async function storeOpenAIKey(apiKey: string) {
    try {
      const status = await storeOpenAIKeychainKey(apiKey);
      setOpenAIKeychainStatus(status);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog("OpenAI key stored in macOS Keychain. The key was not stored in SQLite.", "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("OpenAI key could not be stored. Use OPENAI_API_KEY or check macOS Keychain access.", "warning"), ...current]);
    }
  }

  async function clearUsageLedger() {
    try {
      await resetLocalUsageLedger();
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog("Local model usage ledger reset.", "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Usage ledger reset failed.", "warning"), ...current]);
    }
  }

  async function resetExecutionDefaults() {
    try {
      const settings = await resetExecutionSettings();
      setExecutionSettings(settings);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog("Execution settings reset to 16GB MacBook defaults.", "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Execution settings reset failed because the backend is offline.", "warning"), ...current]);
    }
  }

  async function optimizeExecutionSettings() {
    try {
      const settings = await optimizeExecutionForMachine();
      setExecutionSettings(settings);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog("Execution settings optimized for this 16GB MacBook profile.", "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Execution optimization failed because the backend is offline.", "warning"), ...current]);
    }
  }

  async function generateExecutionRecommendations() {
    try {
      const recommendations = await recommendExecutionSettings();
      setExecutionRecommendations(recommendations);
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Execution Intelligence generated ${recommendations.length} optimization recommendation(s).`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Execution recommendations could not be generated because the backend is offline.", "warning"), ...current]);
    }
  }

  async function runModelBenchmark(model: string) {
    try {
      const result = await benchmarkOllamaModel({ model, timeoutSeconds: 30 });
      setBenchmarkResults((current) => [result, ...current]);
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Benchmark ${result.success ? "completed" : "failed"} for ${result.model}.`, result.success ? "success" : "warning"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Model benchmark could not run. Ollama or backend may be offline.", "warning"), ...current]);
    }
  }

  async function runAllModelBenchmarks() {
    try {
      const results = await benchmarkAllOllamaModels();
      setBenchmarkResults((current) => [...results, ...current]);
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Benchmark-all returned ${results.length} local model result(s).`, "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Benchmark-all could not run. Ollama or backend may be offline.", "warning"), ...current]);
    }
  }

  async function refreshDatabaseSystem() {
    try {
      const [status, integrity] = await Promise.all([getDatabaseStatus(), runIntegrityCheck()]);
      setDatabaseStatus(status);
      setIntegrityCheck(integrity);
      setActivityLog((current) => [createLog("Database status and integrity refreshed.", "info"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Database status refresh failed because the backend is offline.", "warning"), ...current]);
    }
  }

  async function exportPersistenceData() {
    try {
      const payload = await exportSystemData();
      const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
      const url = window.URL.createObjectURL(blob);
      const anchor = document.createElement("a");
      anchor.href = url;
      anchor.download = `mission-control-export-${payload.exportedAt.replace(/[:.]/g, "-")}.json`;
      anchor.click();
      window.URL.revokeObjectURL(url);
      setActivityLog((current) => [createLog("System export created from persisted backend data.", "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("System export failed because the backend is offline.", "warning"), ...current]);
    }
  }

  async function createDatabaseBackup() {
    try {
      const backup = await createSystemBackup();
      setLastBackup(backup);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Database backup created at ${backup.backupPath}.`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Database backup failed because the backend is offline.", "warning"), ...current]);
    }
  }

  async function resetBackendPersistence(confirmation: string) {
    try {
      const result = await resetBackendLocalData({
        confirmation,
        createBackup: true,
      });
      setLastBackup((current) => current ?? (result.backupPath
        ? { success: true, backupPath: result.backupPath, createdAt: result.resetAt, sizeBytes: 0 }
        : undefined));
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Backend local data reset completed. Backup: ${result.backupPath ?? "not created"}.`, "warning"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Backend local data reset failed or confirmation was invalid.", "warning"), ...current]);
    }
  }

  async function runAgentExecutionTest(input: {
    agentName: string;
    division: string;
    taskType: string;
    prompt: string;
  }) {
    try {
      const execution = await executeAgent({
        ...input,
        riskLevel: "low",
        requiredCapabilities: [],
        context: { source: "runtime_panel_test" },
      });
      setAgentExecutions((current) => mergeById([execution], current));
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(
          `Agent test executed for ${execution.agentName} via ${execution.selectedProvider}/${execution.selectedModel} (${execution.executionMode.replace(/_/g, " ")}).`,
          execution.executionMode === "real_model" ? "success" : "warning",
        ),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Agent execution test failed because the backend is offline.", "warning"), ...current]);
    }
  }

  async function testSafeTool(toolId: string) {
    try {
      const execution = await executeTool({
        toolId,
        agentName: "Alfonzo - Boss Agent",
        division: "Command",
        requestedAction: "safe_health_check",
        riskLevel: "low",
        inputPreview: "User requested safe tool-access health check from Tool Access Center.",
      });
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(
          `Tool ${execution.toolName} test returned ${execution.status.replace(/_/g, " ")}.`,
          execution.status === "completed" ? "success" : "warning",
        ),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Tool test failed because the backend is offline or tool access was blocked.", "warning"), ...current]);
    }
  }

  async function buildMissionPlan(goal: string) {
    try {
      const plan = await createOrchestratorPlan(goal);
      const [gates, decisions] = await Promise.all([fetchApprovalGates(), fetchModelRouteDecisions()]);
      setMissionPlan(plan);
      setApprovalGates(gates);
      setRouteDecisions(decisions);
      await refreshRuntimeLayer();
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "connected",
        detail: "FastAPI backend responded on 127.0.0.1:8765",
      });
      setActivityLog((current) => [
        createLog(`Alfonzo - Boss Agent created mission plan "${plan.title}" with ${plan.steps.length} steps.`, "success"),
        ...plan.steps.map((step) => createLog(`Step assigned: ${step.title} -> ${step.assignedAgent}.`, "info")),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [
        createLog("Alfonzo could not create an autonomous mission plan because the backend is offline.", "warning"),
        ...current,
      ]);
    }
  }

  async function runSafeOrchestratorSteps() {
    if (!missionPlan) return;
    try {
      const run = await runOrchestratorPlan(missionPlan.id);
      const [plan, runs, gates, backendLeads, audits, memories, decisions] = await Promise.all([
        fetchMissionPlan(missionPlan.id),
        fetchOrchestratorRuns(),
        fetchApprovalGates(),
        fetchBackendLeads(),
        fetchWebsiteAudits(),
        fetchLearningMemory(),
        fetchModelRouteDecisions(),
      ]);
      setMissionPlan(plan);
      setOrchestratorRuns(runs);
      setApprovalGates(gates);
      setBusinessLeads((current) => mergeById(backendLeads, current));
      setWebsiteAudits(audits);
      setLearningMemory(memories);
      setRouteDecisions(decisions);
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        ...run.logs.map((log) => ({ ...log, message: `[Orchestrator] ${log.message}` })),
        createLog(`Autonomous run ${run.status.replace(/_/g, " ")}.`, run.status === "failed" ? "danger" : "success"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [
        createLog("Autonomous safe-step run failed or backend is offline.", "warning"),
        ...current,
      ]);
    }
  }

  async function runAutonomousMode() {
    try {
      const cycle = await startAutonomousRun();
      const [state, cycles, routines, gates, backendLeads, trends, opportunities] = await Promise.all([
        fetchAutonomousRunState(),
        fetchAutonomousCycles(),
        fetchAutonomousRoutines(),
        fetchApprovalGates(),
        fetchBackendLeads(),
        fetchBackendTrends(),
        fetchBackendOpportunities(),
      ]);
      setAutonomousRunState(state);
      setAutonomousCycles(cycles);
      setAutonomousRoutines(routines);
      setApprovalGates(gates);
      setBusinessLeads((current) => mergeById(backendLeads, current));
      setTrendItems(trends);
      setMarketOpportunities(opportunities);
      await refreshRuntimeLayer();
      setActivityLog((current) => [
        createLog(`Alfonzo completed autonomous cycle ${cycle.cycleNumber}: ${cycle.status.replace(/_/g, " ")}.`, cycle.status === "failed" ? "danger" : "success"),
        createLog(cycle.findingsSummary || "Safe autonomous routines ran.", "info"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Autonomous Run Mode failed or backend is offline.", "warning"), ...current]);
    }
  }

  async function setAutonomousModeStatus(action: "pause" | "stop" | "resume") {
    try {
      const state = await (action === "pause" ? pauseAutonomousRun() : action === "stop" ? stopAutonomousRun() : resumeAutonomousRun());
      setAutonomousRunState(state);
      setActivityLog((current) => [createLog(`Autonomous mode ${action} command recorded.`, "info"), ...current]);
    } catch {
      setActivityLog((current) => [createLog(`Autonomous mode ${action} failed because the backend is offline.`, "warning"), ...current]);
    }
  }

  async function updateAutonomousRoutine(routineId: string, enabled: boolean) {
    try {
      const updated = await patchAutonomousRoutine(routineId, { enabled });
      setAutonomousRoutines((current) => current.map((routine) => routine.id === routineId ? updated : routine));
      setActivityLog((current) => [createLog(`${updated.name} routine ${enabled ? "enabled" : "disabled"}.`, "info"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Routine update failed because the backend is offline.", "warning"), ...current]);
    }
  }

  async function testOpenAIProviderConnection() {
    try {
      const status = await testOpenAIProvider();
      setOpenAIStatus(status);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`OpenAI provider test: ${status.status}. ${status.detail}`, status.status === "connected" ? "success" : "warning"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("OpenAI provider test failed or provider is not configured.", "warning"), ...current]);
    }
  }

  async function connectGmailProvider() {
    try {
      const auth = await fetchGmailAuthUrl();
      if (auth.authUrl) {
        window.open(auth.authUrl, "_blank", "noopener,noreferrer");
        setActivityLog((current) => [createLog("Opened Gmail OAuth flow. Complete it in the browser, then refresh Gmail status.", "info"), ...current]);
      } else {
        setActivityLog((current) => [createLog(auth.blocker ?? "Gmail OAuth credentials are not configured.", "warning"), ...current]);
      }
    } catch {
      setActivityLog((current) => [createLog("Could not start Gmail OAuth flow because the backend is offline.", "warning"), ...current]);
    }
  }

  async function refreshGmailProvider() {
    try {
      const status = await fetchGmailStatus();
      setMailProviderStatus(status);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Gmail status: ${status.status.replace(/_/g, " ")}.`, status.status === "connected" ? "success" : "info"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Gmail status refresh failed.", "warning"), ...current]);
    }
  }

  async function testGmailConnection() {
    try {
      const status = await testGmailProvider();
      setMailProviderStatus(status);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Gmail test: ${status.status.replace(/_/g, " ")}. ${status.error ?? status.notes}`, status.status === "connected" ? "success" : "warning"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Gmail test failed or Gmail is not connected.", "warning"), ...current]);
    }
  }

  async function disconnectGmailProvider() {
    try {
      const status = await disconnectGmail();
      setMailProviderStatus(status);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog("Disconnected Gmail and removed the local OAuth token.", "warning"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Gmail disconnect failed.", "warning"), ...current]);
    }
  }

  async function fetchRecentGmail() {
    try {
      const messages = await fetchGmailMessages(10);
      setMailMessages((current) => mergeById(messages, current));
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Fetched ${messages.length} recent Gmail message summary record(s).`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Gmail message fetch blocked. Connect Gmail first or use sample/manual mode.", "warning"), ...current]);
    }
  }

  async function importMailSamples() {
    try {
      const messages = await importSampleMailMessages();
      setMailMessages(messages);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Imported ${messages.length} sample mail message(s).`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Sample mail import failed because the backend is offline.", "warning"), ...current]);
    }
  }

  async function createLocalMailDraft(input: { to: string; subject: string; body: string }) {
    try {
      const draft = await createMailDraft({
        purpose: "manual",
        to: input.to,
        subject: input.subject,
        body: input.body,
        tone: "professional",
        status: "local_draft",
        approvalRequired: true,
        createdByAgent: "Email Draft Agent",
      });
      setMailDrafts((current) => [draft, ...current]);
      setActivityLog((current) => [createLog(`Created local mail draft "${draft.subject}". No email sent.`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Local mail draft creation failed.", "warning"), ...current]);
    }
  }

  async function createLocalAdminTask(input: { title: string; description: string }) {
    try {
      const taskInput: AdminTaskCreate = {
        title: input.title,
        description: input.description,
        category: "other",
        priority: "medium",
        status: "todo",
        source: "manual",
        assignedAgent: "Admin Task Agent",
        approvalRequired: false,
      };
      const task = await createAdminTask(taskInput);
      setAdminTasks((current) => [task, ...current]);
      setActivityLog((current) => [createLog(`Created admin task "${task.title}".`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Admin task creation failed.", "warning"), ...current]);
    }
  }

  async function runMailReview() {
    try {
      const mode = mailProviderStatus?.status === "connected" ? "provider" : "sample";
      const run = await runMailAdminReview({ mode, maxMessages: 5 });
      const [messages, drafts, tasks, gates] = await Promise.all([
        fetchMailMessages(),
        fetchMailDrafts(),
        fetchAdminTasks(),
        fetchApprovalGates(),
      ]);
      setMailWorkflowRuns((current) => [run, ...current]);
      setMailMessages(messages);
      setMailDrafts(drafts);
      setAdminTasks(tasks);
      setApprovalGates(gates);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(run.summary, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Mail/Admin Review failed because the backend is offline.", "warning"), ...current]);
    }
  }

  async function requestDraftSendApproval(draftId: string) {
    try {
      const draft = await requestMailSendApproval(draftId);
      const gates = await fetchApprovalGates();
      setMailDrafts((current) => current.map((item) => item.id === draft.id ? draft : item));
      setApprovalGates(gates);
      setActivityLog((current) => [createLog(`Send approval requested for "${draft.subject}".`, "warning"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Could not request send approval for mail draft.", "warning"), ...current]);
    }
  }

  async function createProviderMailDraft(draftId: string) {
    try {
      const draft = await createGmailDraft({ localDraftId: draftId });
      setMailDrafts((current) => current.map((item) => item.id === draft.id ? draft : item));
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`Created Gmail draft "${draft.subject}". No email sent.`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Gmail draft creation blocked. Connect Gmail and make sure the draft has to, subject, and body.", "warning"), ...current]);
    }
  }

  async function sendApprovedDraft(draftId: string) {
    try {
      const draft = mailProviderStatus?.status === "connected" ? await sendApprovedGmailDraft(draftId) : await sendApprovedMailDraft(draftId);
      setMailDrafts((current) => current.map((item) => item.id === draft.id ? draft : item));
      setActivityLog((current) => [createLog(`Mail draft sent: ${draft.subject}.`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Send blocked. Gmail must be connected, a Gmail draft must exist, and the approval gate must be approved.", "warning"), ...current]);
    }
  }

  async function runEcommerceScan(input: { goal: string; platformFocus: EcommercePlatformFocus; niche?: string; maxIdeas: number }) {
    try {
      const run = await runEcommerceOpportunityScan({ ...input, mode: "placeholder" });
      const [ideas, concepts, drafts, pricing, reviews, gates, feedback] = await Promise.all([
        fetchEcommerceIdeas(),
        fetchProductConcepts(),
        fetchListingDrafts(),
        fetchPricingAnalyses(),
        fetchIPRiskReviews(),
        fetchApprovalGates(),
        fetchEcommerceFeedback(),
      ]);
      setEcommerceWorkflowRuns((current) => [run, ...current]);
      setEcommerceIdeas(ideas);
      setProductConcepts(concepts);
      setListingDrafts(drafts);
      setPricingAnalyses(pricing);
      setIpRiskReviews(reviews);
      setApprovalGates(gates);
      setEcommerceFeedback(feedback);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(run.summary, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("E-Commerce Opportunity Scan failed because the backend is offline or blocked.", "warning"), ...current]);
    }
  }

  async function runEcommerceIdeaAction(ideaId: string, action: "concept" | "listing" | "pricing" | "ip") {
    try {
      if (action === "concept") await createEcommerceConcept(ideaId);
      if (action === "listing") await draftEcommerceListing(ideaId);
      if (action === "pricing") await createEcommercePricingAnalysis(ideaId);
      if (action === "ip") await runEcommerceIPRiskReview(ideaId);
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog(`E-Commerce ${action} action completed in local draft mode.`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog(`E-Commerce ${action} action failed.`, "warning"), ...current]);
    }
  }

  async function archiveEcommerceIdea(ideaId: string) {
    try {
      await patchEcommerceIdea(ideaId, { status: "archived" });
      await refreshRuntimeLayer();
      setActivityLog((current) => [createLog("E-Commerce idea archived locally.", "warning"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Could not archive E-Commerce idea.", "warning"), ...current]);
    }
  }

  async function submitEcommerceIdeaFeedback(ideaId: string, feedbackType: EcommerceFeedbackType) {
    try {
      const feedback = await submitEcommerceFeedback({ relatedIdeaId: ideaId, feedbackType });
      setEcommerceFeedback((current) => [feedback, ...current]);
      setActivityLog((current) => [createLog(`E-Commerce feedback recorded: ${feedbackType.replace(/_/g, " ")}.`, "success"), ...current]);
    } catch {
      setActivityLog((current) => [createLog("Could not record E-Commerce feedback.", "warning"), ...current]);
    }
  }

  async function decideGate(gateId: string, approved: boolean) {
    try {
      await (approved ? approveApprovalGate(gateId) : rejectApprovalGate(gateId));
      const [gates, plan] = await Promise.all([
        fetchApprovalGates(),
        missionPlan ? fetchMissionPlan(missionPlan.id) : Promise.resolve(undefined),
      ]);
      setApprovalGates(gates);
      if (plan) setMissionPlan(plan);
      setActivityLog((current) => [
        createLog(`Approval gate ${approved ? "approved" : "rejected"} by user.`, approved ? "success" : "warning"),
        ...current,
      ]);
    } catch {
      setActivityLog((current) => [createLog("Approval gate decision could not be recorded.", "warning"), ...current]);
    }
  }

  function createOutreachDraft(leadId: string) {
    const now = timestamp();
    const lead = businessLeads.find((candidate) => candidate.id === leadId);
    if (!lead) return;

    setBusinessLeads((current) =>
      current.map((candidate) =>
        candidate.id === leadId
          ? {
              ...candidate,
              status: "outreach_drafted",
              assignedAgent: "Outreach Agent",
              approvalRequirement: "approval_required_before_contact",
              updatedAt: now,
              outreachDraft: {
                id: crypto.randomUUID(),
                leadId,
                subject: `Quick idea for ${candidate.businessName}`,
                body: `Hi ${candidate.businessName} team - I noticed a few opportunities around ${candidate.weaknesses[0].toLowerCase()}. A practical first step would be ${candidate.suggestedOffer.toLowerCase()} This is a draft only and cannot be sent without approval.`,
                status: "awaiting_approval",
                approvalRequirement: "approval_required_before_contact",
                createdAt: now,
                updatedAt: now,
              },
            }
          : candidate,
      ),
    );
    setActivityLog((current) => [
      createLog(`Outreach draft created locally for "${lead.businessName}". Sending remains approval-gated.`, "warning"),
      ...current,
    ]);
  }

  function resetLocalData() {
    clearMissionControlStorage();
    setMissions([]);
    setSelectedMissionId(undefined);
    setOperatorAssessments([]);
    setBusinessLeads([]);
    setMemoryNotes(createInitialMemory());
    setActivityLog([
      createLog("Local Mission Control data was cleared. Fresh local state initialized.", "warning"),
      ...createInitialLog(),
    ]);
  }

  const sectionPurpose: Record<AppSection, string> = {
    floor: "Watch Alfonzo, agents, workflows, tools, approvals, and logs from the spatial operations floor.",
    command: "Tell Alfonzo what outcome you want. He routes divisions, tools, agents, plans, and approvals.",
    live: "Move from development mode into live-safe operation: OpenAI setup, real source readiness, approvals, and work logs.",
    agents: "Watch agent workspaces, produced artifacts, workflow templates, QA/review status, XP, and approval blockers.",
    operations: "Watch mission plans, steps, approvals, run history, manual missions, and logs.",
    divisions: "Inspect specialized business areas and the workflows each division owns.",
    tools: "See what agents can actually use, what is connected, and what remains blocked.",
    learning: "Teach the system what is useful through feedback, insights, scoring, and memory.",
    system: "Backups, database status, guardrails, docs, integrations, and local app settings.",
  };

  const sections: { id: AppSection; label: string }[] = [
    { id: "floor", label: "Command Floor" },
    { id: "command", label: "Command Center" },
    { id: "operations", label: "Operations" },
    { id: "agents", label: "Agent Hubs" },
    { id: "divisions", label: "Divisions" },
    { id: "tools", label: "Tools & Access" },
    { id: "live", label: "Live Ops" },
    { id: "learning", label: "Learning" },
    { id: "system", label: "System" },
  ];

  return (
    <div className={`app-shell spatial-shell ${activeSection === "floor" && commandFloorVersion === "v2" ? "floor-v2-mode" : ""} ${activeSection === "floor" && (commandFloorVersion === "prototype" || commandFloorVersion === "3d") ? "floor-prototype-mode" : ""}`}>
      <aside className="app-sidebar">
        <div className="sidebar-brand">
          <span className="brand-mark">MC</span>
          <div>
            <strong>Mission Control</strong>
            <small>Alfonzo operations</small>
          </div>
        </div>
        <nav className="sidebar-nav" aria-label="Mission Control sections">
          {sections.map((section) => (
            <button
              className={activeSection === section.id ? "active" : ""}
              key={section.id}
              onClick={() => setActiveSection(section.id)}
              type="button"
            >
              {section.label}
            </button>
          ))}
        </nav>
        <div className="sidebar-status">
          <span><strong>Alfonzo</strong>{alfonzoStatus?.fallbackActive ? "fallback" : alfonzoStatus?.selectedProvider ?? "unknown"}</span>
          <span><strong>Backend</strong>{backendHealth.status}</span>
          <span><strong>OpenAI</strong>{openAIStatus?.status ?? "unknown"}</span>
          <span><strong>Ollama</strong>{ollamaHealth?.available ? "connected" : "offline"}</span>
          <span><strong>Gmail</strong>{mailProviderStatus?.status ?? "unknown"}</span>
        </div>
      </aside>

      <main className="app-main">
        <header className="top-command-bar">
          <form className="global-command-form" onSubmit={submitGlobalCommand}>
            <input
              value={globalCommand}
              onChange={(event) => setGlobalCommand(event.target.value)}
              placeholder="Ask Alfonzo or search operations..."
            />
            <button className="primary-button" type="submit">Send</button>
          </form>
          <div className="quick-actions">
            <button onClick={runAutonomousMode} type="button">Run</button>
            <button onClick={() => setAutonomousModeStatus("pause")} type="button">Pause</button>
            <button onClick={() => setActiveSection("live")} type="button">Approvals</button>
            <button onClick={refreshRuntimeLayer} type="button">Refresh</button>
            <button onClick={() => setActiveSection("system")} type="button">System Readiness</button>
          </div>
          <div className="runtime-chip-stack">
            <span>{executionSettings?.mode ?? executionStatus?.currentMode ?? "mode unknown"}</span>
            <span>{alfonzoStatus?.selectedProvider ?? "provider"} / {alfonzoStatus?.selectedModel ?? "model"}</span>
            <span>{runningCount} running</span>
            <span>${(costSummary?.dailyEstimatedUsd ?? 0).toFixed(4)} today</span>
            <span>{currentTime.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</span>
          </div>
        </header>

        <div className="section-purpose active-section-purpose">{sectionPurpose[activeSection]}</div>

        {activeSection === "floor" && (
          <>
            <div className="command-floor-version-toggle">
              <button className={commandFloorVersion === "3d" ? "active" : ""} onClick={() => setCommandFloorVersion("3d")} type="button">3D Command Floor</button>
              <button className={commandFloorVersion === "prototype" ? "active" : ""} onClick={() => setCommandFloorVersion("prototype")} type="button">Prototype Command Floor</button>
              <button className={commandFloorVersion === "v2" ? "active" : ""} onClick={() => setCommandFloorVersion("v2")} type="button">Command Floor V2</button>
              <button className={commandFloorVersion === "classic" ? "active" : ""} onClick={() => setCommandFloorVersion("classic")} type="button">Classic Command Floor</button>
            </div>
            {commandFloorVersion === "3d" ? (
              <CommandFloor3D
                workspaces={agentWorkspaces}
                events={agentWorkspaceEvents}
                artifacts={agentArtifacts}
                workflowRuns={workflowRuns}
                approvalGates={approvalGates}
                tools={toolDefinitions}
                toolExecutions={toolExecutions}
                toolAccessDecisions={toolAccessDecisions}
                routeDecisions={routeDecisions}
                alfonzoStatus={alfonzoStatus}
                executionSettings={executionSettings}
                executionStatus={executionStatus}
                autonomousRunState={autonomousRunState}
                databaseStatus={databaseStatus}
                openAIStatus={openAIStatus}
                ollamaHealth={ollamaHealth}
                mailProviderStatus={mailProviderStatus}
                costSummary={costSummary}
                sourceReadiness={sourceReadiness}
                backendHealth={backendHealth}
                onRefresh={refreshRuntimeLayer}
                onApproveGate={(gateId) => decideGate(gateId, true)}
                onRejectGate={(gateId) => decideGate(gateId, false)}
                onSendCommand={submitUnifiedCommand}
                onOpenSection={(section) => setActiveSection(section)}
                onUsePrototype={() => setCommandFloorVersion("prototype")}
              />
            ) : commandFloorVersion === "prototype" ? (
              <CommandFloorPrototype
                workspaces={agentWorkspaces}
                events={agentWorkspaceEvents}
                artifacts={agentArtifacts}
                workflowRuns={workflowRuns}
                approvalGates={approvalGates}
                tools={toolDefinitions}
                toolExecutions={toolExecutions}
                toolAccessDecisions={toolAccessDecisions}
                routeDecisions={routeDecisions}
                alfonzoStatus={alfonzoStatus}
                executionSettings={executionSettings}
                executionStatus={executionStatus}
                autonomousRunState={autonomousRunState}
                databaseStatus={databaseStatus}
                openAIStatus={openAIStatus}
                ollamaHealth={ollamaHealth}
                mailProviderStatus={mailProviderStatus}
                costSummary={costSummary}
                sourceReadiness={sourceReadiness}
                backendHealth={backendHealth}
                onRefresh={refreshRuntimeLayer}
                onApproveGate={(gateId) => decideGate(gateId, true)}
                onRejectGate={(gateId) => decideGate(gateId, false)}
                onSendCommand={submitUnifiedCommand}
                onOpenSection={(section) => setActiveSection(section)}
                onUseLiveFloor={() => setCommandFloorVersion("v2")}
              />
            ) : commandFloorVersion === "v2" ? (
              <CommandFloorV2
                workspaces={agentWorkspaces}
                events={agentWorkspaceEvents}
                artifacts={agentArtifacts}
                workflowRuns={workflowRuns}
                approvalGates={approvalGates}
                tools={toolDefinitions}
                toolExecutions={toolExecutions}
                toolAccessDecisions={toolAccessDecisions}
                routeDecisions={routeDecisions}
                alfonzoStatus={alfonzoStatus}
                executionSettings={executionSettings}
                executionStatus={executionStatus}
                autonomousRunState={autonomousRunState}
                databaseStatus={databaseStatus}
                openAIStatus={openAIStatus}
                ollamaHealth={ollamaHealth}
                mailProviderStatus={mailProviderStatus}
                costSummary={costSummary}
                sourceReadiness={sourceReadiness}
                backendHealth={backendHealth}
                onRefresh={refreshRuntimeLayer}
                onApproveGate={(gateId) => decideGate(gateId, true)}
                onRejectGate={(gateId) => decideGate(gateId, false)}
                onSendCommand={submitUnifiedCommand}
                onOpenSection={(section) => setActiveSection(section)}
                onUseClassic={() => setCommandFloorVersion("classic")}
              />
            ) : (
              <CommandFloor
                workspaces={agentWorkspaces}
                events={agentWorkspaceEvents}
                artifacts={agentArtifacts}
                workflowRuns={workflowRuns}
                approvalGates={approvalGates}
                tools={toolDefinitions}
                toolExecutions={toolExecutions}
                toolAccessDecisions={toolAccessDecisions}
                routeDecisions={routeDecisions}
                alfonzoStatus={alfonzoStatus}
                executionSettings={executionSettings}
                executionStatus={executionStatus}
                autonomousRunState={autonomousRunState}
                databaseStatus={databaseStatus}
                openAIStatus={openAIStatus}
                ollamaHealth={ollamaHealth}
                mailProviderStatus={mailProviderStatus}
                costSummary={costSummary}
                sourceReadiness={sourceReadiness}
                backendHealth={backendHealth}
                onRefresh={refreshRuntimeLayer}
                onApproveGate={(gateId) => decideGate(gateId, true)}
                onRejectGate={(gateId) => decideGate(gateId, false)}
                onSendCommand={submitUnifiedCommand}
                onOpenSection={(section) => setActiveSection(section)}
              />
            )}
          </>
        )}

        {activeSection !== "floor" && (
          <DashboardGrid>
        {activeSection === "command" && (
          <AlfonzoCommandCenter
            latestResponse={latestCommandResponse}
            missionPlan={missionPlan}
            approvalGates={approvalGates}
            recentActivity={activityLog}
            activeMissionCount={activeMissions}
            pendingApprovalCount={approvalCount + approvalGates.filter((gate) => gate.status === "pending").length}
            executionSettings={executionSettings}
            executionStatus={executionStatus}
            alfonzoStatusLabel={alfonzoStatusLabel}
            alfonzoStatus={alfonzoStatus}
            openAIStatus={openAIStatus}
            autonomousRunState={autonomousRunState}
            autonomousCycles={autonomousCycles}
            autonomousRoutines={autonomousRoutines}
            onSubmitCommand={submitUnifiedCommand}
            onRunSafeSteps={runSafeOrchestratorSteps}
            onRunAutonomous={runAutonomousMode}
            onPauseAutonomous={() => setAutonomousModeStatus("pause")}
            onStopAutonomous={() => setAutonomousModeStatus("stop")}
            onResumeAutonomous={() => setAutonomousModeStatus("resume")}
            onToggleRoutine={updateAutonomousRoutine}
            onTestOpenAIProvider={testOpenAIProviderConnection}
          />
        )}

        {activeSection === "live" && (
          <>
            <LiveOperationsPanel
              settings={liveOperationsSettings}
              status={liveOperationsStatus}
              costPreview={liveRunCostPreview}
              alfonzoLiveTestResult={alfonzoLiveTestResult}
              sourceReadiness={sourceReadiness}
              activitySummary={operationsActivitySummary}
              openAIStatus={openAIStatus}
              keychainStatus={openAIKeychainStatus}
              alfonzoStatus={alfonzoStatus}
              costSummary={costSummary}
              onRefresh={refreshRuntimeLayer}
              onEnableGuidedLive={enableGuidedLive}
              onEnableLivePilot={enableLivePilot}
              onPreviewLiveRunCost={previewLowCostLiveRun}
              onRunLowCostLivePilot={runLowCostLivePilot}
              onTestAlfonzoLive={testAlfonzoLiveCall}
              onPauseLive={pauseLiveMode}
              onPatchSettings={updateLiveOperations}
              onStoreOpenAIKey={storeOpenAIKey}
              onTestOpenAI={testOpenAIProviderConnection}
            />
            <ApprovalConsole
              approvals={approvalGates}
              onApprove={(gateId) => decideGate(gateId, true)}
              onReject={(gateId) => decideGate(gateId, false)}
              onRefresh={refreshRuntimeLayer}
            />
          </>
        )}

        {activeSection === "agents" && (
          <AgentHubsPanel
            workspaces={agentWorkspaces}
            events={agentWorkspaceEvents}
            artifacts={agentArtifacts}
            workflowTemplates={workflowTemplates}
            workflowRuns={workflowRuns}
            routeDecisions={routeDecisions}
            tools={toolDefinitions}
            onRefresh={refreshRuntimeLayer}
            onStartLocalBusinessPipeline={startLocalBusinessServicePipeline}
            onReviewArtifact={(artifactId) => updateArtifactReview(artifactId, "review")}
            onApproveArtifact={(artifactId) => updateArtifactReview(artifactId, "approve")}
            onRejectArtifact={(artifactId) => updateArtifactReview(artifactId, "reject")}
          />
        )}

        {activeSection === "operations" && (
          <>
            <AutonomousOperationsPanel
              missionPlan={missionPlan}
              approvalGates={approvalGates}
              orchestratorRuns={orchestratorRuns}
              onCreatePlan={buildMissionPlan}
              onRunSafeSteps={runSafeOrchestratorSteps}
              onApproveGate={(gateId) => decideGate(gateId, true)}
              onRejectGate={(gateId) => decideGate(gateId, false)}
              onMissionFeedback={submitMissionLearningFeedback}
              onAgentFeedback={submitAgentLearningFeedback}
              onRecommendationFeedback={submitRecommendationLearningFeedback}
            />
            <MissionQueue
              missions={missions}
              agents={agents}
              selectedMissionId={selectedMissionId}
              onSelectMission={setSelectedMissionId}
              onStatusChange={updateMissionStatus}
              onDeleteMission={deleteMission}
            />
            <MissionCreator agents={agents} onCreateMission={addMission} />
            <OperatorConsole
              agents={agents}
              latestAssessment={latestAssessment}
              alfonzoStatusLabel={alfonzoStatusLabel}
              alfonzoRouteDetail={alfonzoRouteDetail}
              onSubmitCommand={submitOperatorCommand}
              onTestAlfonzo={testAlfonzo}
              onAddSuggestedMission={addSuggestedMission}
            />
            <ApprovalPanel
              missions={missions}
              agents={agents}
              onApprove={(missionId) => updateMissionStatus(missionId, "approved")}
              onReject={(missionId) => updateMissionStatus(missionId, "rejected")}
            />
            <ActivityLog entries={activityLog} />
          </>
        )}

        {activeSection === "divisions" && (
          <>
            <BusinessOpportunitiesPanel
              leads={businessLeads}
              websiteAudits={websiteAudits}
              learningMemory={learningMemory}
              scoringAdjustments={scoringAdjustments}
              onCreateScannerMission={createLocalBusinessScanMission}
              onTriggerBackendScan={triggerBackendBusinessScan}
              onRunFloridaScan={runFloridaScan}
              onCreateOutreachDraft={createOutreachDraft}
              onDigitalPresenceAudit={(leadId) => runLeadAction(leadId, "presence")}
              onWebsiteAudit={(leadId) => runLeadAction(leadId, "website")}
              onNoWebsiteOpportunity={(leadId) => runLeadAction(leadId, "noWebsite")}
              onGenerateOffer={(leadId) => runLeadAction(leadId, "offer")}
              onRecordOutcome={recordOutcome}
              onSummarizeLearning={summarizeLearning}
              onLeadFeedback={submitLeadLearningFeedback}
            />
            <MarketTrendsPanel
              trends={trendItems}
              opportunities={marketOpportunities}
              onRunTrendScan={runMarketTrendsScan}
              onGenerateMissions={generateMissionsFromOpportunities}
              onRunScout={runLocalBusinessScout}
            />
            <MailAdminPanel
              providerStatus={mailProviderStatus}
              messages={mailMessages}
              drafts={mailDrafts}
              tasks={adminTasks}
              approvalGates={approvalGates}
              latestRun={mailWorkflowRuns[0]}
              onConnectGmail={connectGmailProvider}
              onRefreshGmail={refreshGmailProvider}
              onTestGmail={testGmailConnection}
              onDisconnectGmail={disconnectGmailProvider}
              onFetchGmail={fetchRecentGmail}
              onImportSamples={importMailSamples}
              onCreateDraft={createLocalMailDraft}
              onCreateGmailDraft={createProviderMailDraft}
              onCreateTask={createLocalAdminTask}
              onRunReview={runMailReview}
              onRequestSendApproval={requestDraftSendApproval}
              onSendApproved={sendApprovedDraft}
            />
            <EcommerceDivisionPanel
              ideas={ecommerceIdeas}
              nicheCount={ecommerceNiches.length}
              feedbackCount={ecommerceFeedback.length}
              concepts={productConcepts}
              listingDrafts={listingDrafts}
              pricingAnalyses={pricingAnalyses}
              ipRiskReviews={ipRiskReviews}
              approvalGates={approvalGates}
              latestRun={ecommerceWorkflowRuns[0]}
              onRunScan={runEcommerceScan}
              onCreateConcept={(ideaId) => runEcommerceIdeaAction(ideaId, "concept")}
              onDraftListing={(ideaId) => runEcommerceIdeaAction(ideaId, "listing")}
              onPricingAnalysis={(ideaId) => runEcommerceIdeaAction(ideaId, "pricing")}
              onIPRiskReview={(ideaId) => runEcommerceIdeaAction(ideaId, "ip")}
              onArchiveIdea={archiveEcommerceIdea}
              onFeedback={submitEcommerceIdeaFeedback}
            />
            <AgentRegistry agents={agents} />
          </>
        )}

        {activeSection === "tools" && (
          <>
            <ToolAccessCenter
              tools={toolDefinitions}
              permissions={toolPermissions}
              executions={toolExecutions}
              decisions={toolAccessDecisions}
              profiles={runtimeProfiles}
              latestExecutions={agentExecutions}
              performance={agentPerformance}
              onRefresh={refreshRuntimeLayer}
              onTestSafeTool={testSafeTool}
            />
            <SlackKanbanPanel />
            <RuntimePanels
              divisions={divisions}
              profiles={runtimeProfiles}
              providers={modelProviders}
              routeDecisions={routeDecisions}
              ollamaHealth={ollamaHealth}
              ollamaModels={ollamaModels}
              latestExecution={latestExecution}
              onRouteFeedback={submitRouteLearningFeedback}
              onRefreshOllama={refreshOllamaRuntime}
              onTestOllama={testOllamaRuntime}
              onExecuteAgent={runAgentExecutionTest}
            />
            <ExecutionControlCenter
              settings={executionSettings}
              status={executionStatus}
              ollamaModels={executionStatus?.availableOllamaModels ?? ollamaModels}
              recommendations={executionRecommendations}
              benchmarkResults={benchmarkResults}
              onPatchSettings={updateExecutionSettings}
              onResetDefaults={resetExecutionDefaults}
              onOptimizeForMachine={optimizeExecutionSettings}
              onGenerateRecommendations={generateExecutionRecommendations}
              onBenchmarkModel={runModelBenchmark}
              onBenchmarkAll={runAllModelBenchmarks}
            />
            <ModelCostControlCenter
              openAIStatus={openAIStatus}
              modelRoles={modelRoles}
              costSettings={costSettings}
              costSummary={costSummary}
              usageLedger={usageLedger}
              pricingConfigs={openAIModelConfigs}
              realDataSettings={realDataSettings}
              onPatchCostSettings={updateCostGovernance}
              onPatchOpenAISettings={updateOpenAISettings}
              onPatchModelRole={updateModelRole}
              onPatchRealDataSettings={updateRealDataMode}
              onResetUsageLedger={clearUsageLedger}
              onTestOpenAIProvider={testOpenAIProviderConnection}
            />
            <SystemStatusPanel serviceHealth={systemStatus} onCheckBackend={testBackendHealth} />
            <IntegrationsPanel />
          </>
        )}

        {activeSection === "learning" && (
          <>
            <LearningCenterPanel
              insights={learningInsights}
              scoringAdjustments={scoringAdjustments}
              performance={agentPerformance}
              agentFeedback={agentFeedback}
              missionFeedback={missionFeedback}
              leadFeedback={leadFeedback}
              recommendationFeedback={recommendationFeedback}
              routeFeedback={routeFeedback}
              onGenerateInsights={generateInsights}
              onRecalculateScoring={recalculateScoring}
              onRecalculatePerformance={recalculatePerformance}
            />
            <MemoryPanel notes={memoryNotes} onAddNote={addMemoryNote} />
          </>
        )}

        {activeSection === "system" && (
          <>
            <ProductionReadinessPanel />
            <SystemDataPanel
              databaseStatus={databaseStatus}
              integrityCheck={integrityCheck}
              lastBackup={lastBackup}
              onRefresh={refreshDatabaseSystem}
              onExport={exportPersistenceData}
              onBackup={createDatabaseBackup}
              onReset={resetBackendPersistence}
            />
            <GuardrailsPanel onResetLocalData={resetLocalData} />
            <DoctrinePanel />
          </>
        )}
          </DashboardGrid>
        )}
      </main>
    </div>
  );
}

export default App;
