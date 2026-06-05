export type AgentStatus =
  | "idle"
  | "queued"
  | "running"
  | "blocked"
  | "needs approval"
  | "completed"
  | "failed";

export type MissionStatus =
  | "queued"
  | "running"
  | "needs approval"
  | "approved"
  | "rejected"
  | "completed"
  | "failed";

export type MissionPriority = "low" | "medium" | "high" | "critical";

export type MissionCategory =
  | "research"
  | "coding"
  | "ecommerce"
  | "finance"
  | "news"
  | "automation"
  | "local_business"
  | "planning"
  | "other";

export type RiskLevel = "low" | "medium" | "high" | "critical";
export type ExecutionMode =
  | "real_model"
  | "openai_live"
  | "ollama_local"
  | "deterministic_fallback"
  | "deterministic_emergency_fallback"
  | "placeholder"
  | "failed"
  | "blocked_missing_provider"
  | "blocked_cost_governance"
  | "blocked_real_data_required";
export type ExecutionModeSetting = "economy" | "balanced" | "high_intelligence" | "local_only" | "fallback_only" | "custom";

export interface Agent {
  id: string;
  name: string;
  role: string;
  status: AgentStatus;
  currentMission?: string;
  lastActivity: string;
  capabilityTags: string[];
}

export interface Mission {
  id: string;
  title: string;
  description: string;
  priority: MissionPriority;
  assignedAgentId: string;
  category: MissionCategory;
  requiresApproval: boolean;
  status: MissionStatus;
  createdAt: string;
  updatedAt: string;
}

export interface ActivityLogEntry {
  id: string;
  timestamp: string;
  message: string;
  tone: "info" | "success" | "warning" | "danger";
}

export interface MemoryNote {
  id: string;
  timestamp: string;
  content: string;
}

export interface OperatorAssessment {
  id: string;
  command: string;
  createdAt: string;
  brutalAssessment: string;
  objective: string;
  recommendedMission: string;
  assignedAgent: string;
  priority: MissionPriority;
  riskLevel: RiskLevel;
  approvalRequired: boolean;
  requiredTools: string[];
  blockers: string[];
  nextAction: string;
  reason: string;
  suggestedMission: Omit<Mission, "id" | "createdAt" | "updatedAt" | "status">;
  executionMode?: ExecutionMode;
  selectedProvider?: string;
  selectedModel?: string;
  routeReason?: string;
}

export interface CommandClassification {
  detectedDivision: string;
  detectedIntent: string;
  recommendedWorkflow: string;
  requiredAgents: string[];
  requiredTools: string[];
  riskLevel: RiskLevel;
  approvalRequired: boolean;
  canRunNow: boolean;
  blockers: string[];
  nextAction: string;
}

export interface CommandCenterResponse {
  id: string;
  command: string;
  createdAt: string;
  assessment: OperatorAssessment;
  classification: CommandClassification;
  missionPlan?: MissionPlanDetail;
  timeline: string[];
  toolWarnings: string[];
  recommendedNextActions: string[];
}

export type BusinessCategory =
  | "restaurant"
  | "fitness"
  | "home_services"
  | "beauty"
  | "medical"
  | "professional_services"
  | "retail"
  | "other";

export type LeadOpportunityScore = number;

export type LeadSource =
  | "sample"
  | "placeholder"
  | "manual"
  | "imported"
  | "live_researched"
  | "public_website"
  | "public_social"
  | "local_directory"
  | "referral";

export type LeadStatus =
  | "discovered"
  | "researching"
  | "audited"
  | "offer_ready"
  | "outreach_drafted"
  | "awaiting_approval"
  | "approved_to_contact"
  | "contacted"
  | "replied"
  | "rejected"
  | "archived";

export type ApprovalRequirement =
  | "none"
  | "draft_only"
  | "approval_required_before_contact"
  | "approval_required_before_spend";

export interface BusinessAudit {
  id: string;
  leadId: string;
  websiteFindings: string[];
  socialFindings: string[];
  seoFindings: string[];
  recommendedOffer: string;
  createdAt: string;
}

export interface OutreachDraft {
  id: string;
  leadId: string;
  subject: string;
  body: string;
  status: "draft" | "awaiting_approval" | "approved" | "sent_placeholder";
  approvalRequirement: ApprovalRequirement;
  createdAt: string;
  updatedAt: string;
}

export interface BusinessLead {
  id: string;
  businessName: string;
  category: BusinessCategory;
  city?: string;
  state?: string;
  locationLabel?: string;
  location: string;
  websiteUrl?: string;
  websiteStatus?: "present" | "missing" | "unknown" | "broken";
  socialUrls: string[];
  socialPresenceStatus?: "strong" | "average" | "weak" | "missing" | "unknown";
  googleBusinessStatus?: "strong" | "average" | "weak" | "missing" | "unknown";
  contactEmail?: string;
  phone?: string;
  source: LeadSource;
  sourceType?: "placeholder" | "manual" | "imported" | "live_researched";
  digitalPresenceSummary?: string;
  weaknesses: string[];
  suggestedOffer: string;
  opportunityScore: LeadOpportunityScore;
  confidenceScore?: number;
  estimatedValue?: "low" | "medium" | "high" | "unknown";
  difficultyScore?: number;
  riskLevel?: RiskLevel;
  status: LeadStatus;
  assignedAgent: string;
  outreachDraft?: OutreachDraft;
  approvalRequirement: ApprovalRequirement;
  createdAt: string;
  updatedAt: string;
}

export interface WebsiteAudit {
  id: string;
  leadId?: string;
  businessName?: string;
  websiteUrl: string;
  city?: string;
  status: "queued" | "running" | "completed" | "failed";
  findings: string[];
  overallScore: number;
  opportunityScore: number;
  confidenceScore: number;
  suggestedServicePackage: string;
  recommendedOutreachAngle: string;
  createdAt: string;
  updatedAt: string;
}

export interface DigitalPresenceAudit {
  id: string;
  leadId: string;
  hasWebsite: "yes" | "no" | "unknown";
  websiteStatus: "present" | "missing" | "unknown" | "broken";
  websiteQuality: "strong" | "average" | "weak" | "missing";
  socialPresenceStatus: "strong" | "average" | "weak" | "missing" | "unknown";
  googleBusinessStatus: "strong" | "average" | "weak" | "missing" | "unknown";
  contactFunnelStatus: "strong" | "average" | "weak" | "missing";
  bookingLeadCaptureStatus: "present" | "missing" | "unknown";
  brandConsistencyStatus: "strong" | "average" | "weak" | "missing" | "unknown";
  confidenceScore: number;
  findings: string[];
  recommendedNextAgent: string;
  createdAt: string;
  updatedAt: string;
}

export interface LearningMemory {
  id: string;
  memoryType: string;
  title: string;
  content: string;
  relatedCity?: string;
  relatedCategory?: string;
  relatedAgent?: string;
  confidence: number;
  impactScore: number;
  createdAt: string;
  updatedAt: string;
}

export interface LocalMarketProfile {
  id: string;
  city: string;
  niches: string[];
  currentTrends: string[];
  promisingCategories: string[];
  avoidedCategories: string[];
  notes: string;
  updatedAt: string;
}

export type OpportunityCategory =
  | "local SEO"
  | "social media marketing"
  | "website redesign"
  | "automation"
  | "AI chatbot"
  | "review management"
  | "e-commerce"
  | "content creation"
  | "other";

export interface TrendItem {
  id: string;
  title: string;
  summary: string;
  sourceName: string;
  sourceUrl?: string;
  publishedAt?: string;
  fetchedAt: string;
  rawCategory: string;
}

export interface MarketOpportunity {
  id: string;
  trendItemId: string;
  category: OpportunityCategory;
  score: number;
  whyItMatters: string;
  recommendedBusinessTypes: string[];
  suggestedMissionTitle: string;
  suggestedMissionDescription: string;
  practicality: number;
  likelyProfit: number;
  executionDifficulty: number;
  risk: RiskLevel;
  createdAt: string;
}

export type MissionPlanStatus = "planned" | "running" | "paused_for_approval" | "completed" | "failed";
export type MissionStepStatus = "queued" | "running" | "completed" | "failed" | "skipped" | "blocked" | "awaiting_approval";
export type ApprovalGateStatus = "pending" | "approved" | "rejected";

export interface MissionStep {
  id: string;
  missionPlanId: string;
  stepNumber: number;
  title: string;
  description: string;
  division: string;
  assignedAgent: string;
  status: MissionStepStatus;
  dependsOnStepIds: string[];
  riskLevel: RiskLevel;
  approvalRequired: boolean;
  input: Record<string, unknown>;
  output: Record<string, unknown>;
  selectedProvider?: string;
  selectedModel?: string;
  executionMode?: ExecutionMode;
  fallbackUsed?: boolean;
  fallbackReason?: string;
  executionResultId?: string;
  routeReason?: string;
  settingInfluence?: string;
  durationMs?: number;
  timeoutSeconds?: number;
  error?: string;
  requiredTools: string[];
  toolAccessStatus: string;
  toolExecutionIds: string[];
  blockedReason?: string;
  approvalGateId?: string;
  createdAt: string;
  updatedAt: string;
}

export interface MissionPlan {
  id: string;
  title: string;
  originalGoal: string;
  createdBy: "Alfonzo" | string;
  status: MissionPlanStatus;
  priority: MissionPriority;
  riskLevel: RiskLevel;
  approvalRequired: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface MissionPlanDetail extends MissionPlan {
  steps: MissionStep[];
}

export interface ApprovalGate {
  id: string;
  missionPlanId: string;
  missionStepId?: string;
  approvalType: string;
  reason: string;
  requestedAction: string;
  requestingAgent?: string;
  division?: string;
  riskLevel?: RiskLevel;
  externalFacing?: boolean;
  paidAction?: boolean;
  destructive?: boolean;
  summary?: string;
  payloadPreview?: string;
  expectedResult?: string;
  rollbackNote?: string;
  status: ApprovalGateStatus;
  createdAt: string;
  decidedAt?: string;
}

export interface OrchestratorRun {
  id: string;
  missionPlanId: string;
  status: MissionPlanStatus;
  startedAt: string;
  completedAt?: string;
  summary: string;
  logs: ActivityLogEntry[];
}

export type AutonomyLevel = "manual" | "assisted" | "autonomous_safe_only" | "approval_required" | "disabled";
export type CostSensitivity = "low" | "medium" | "high";
export type ProviderStatus = "connected" | "configured" | "enabled" | "disabled" | "disconnected" | "not_configured" | "unavailable" | "error";

export interface Division {
  id: string;
  name: string;
  description: string;
  status: "active" | "idle" | "needs_setup" | "disabled";
  agents: string[];
  activeMissionCount: number;
  completedMissionCount: number;
  requiresSetup: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface AgentRuntimeProfile {
  id: string;
  agentName: string;
  division: string;
  role: string;
  preferredModelProvider: string;
  preferredModel: string;
  fallbackModelProvider: string;
  fallbackModel: string;
  taskTypes: string[];
  autonomyLevel: AutonomyLevel;
  maxRiskAllowedWithoutApproval: RiskLevel;
  toolPermissions: string[];
  memoryAccessLevel: "none" | "read" | "write" | "read_write";
  costSensitivity: CostSensitivity;
  enabled: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface ModelProvider {
  id: string;
  name: string;
  type: "local" | "cloud" | "coding_agent" | "workflow_engine";
  status: ProviderStatus;
  supportsStreaming: boolean;
  supportsToolUse: boolean;
  supportsVision: boolean;
  supportsCodeExecution: boolean;
  notes: string;
}

export type ToolStatus = "available" | "connected" | "disconnected" | "not_configured" | "disabled" | "error";
export type ToolAutonomyLevel = "autonomous_safe" | "approval_required" | "manual_only" | "disabled";
export type ToolExecutionStatus = "completed" | "failed" | "blocked" | "approval_required";
export type ToolAccessDecisionValue = "allowed" | "blocked" | "approval_required";

export interface ToolDefinition {
  id: string;
  name: string;
  description: string;
  category: string;
  status: ToolStatus;
  riskLevel: RiskLevel;
  autonomyLevel: ToolAutonomyLevel;
  allowedAgents: string[];
  allowedDivisions: string[];
  requiredCapabilities: string[];
  requiresApprovalForUse: boolean;
  requiresApprovalForExternalAction: boolean;
  readOnly: boolean;
  draftOnly: boolean;
  writeEnabled: boolean;
  destructive: boolean;
  externalFacing: boolean;
  paidAction: boolean;
  credentialRequired: boolean;
  configured: boolean;
  lastHealthCheckAt?: string;
  notes: string;
  createdAt: string;
  updatedAt: string;
}

export interface ToolPermission {
  id: string;
  toolId: string;
  agentName: string;
  division: string;
  canUse: boolean;
  canRead: boolean;
  canDraft: boolean;
  canWrite: boolean;
  canExecute: boolean;
  requiresApproval: boolean;
  maxRiskAllowedWithoutApproval: RiskLevel;
  createdAt: string;
  updatedAt: string;
}

export interface ToolExecutionRecord {
  id: string;
  toolId: string;
  toolName: string;
  agentName: string;
  division: string;
  missionPlanId?: string;
  missionStepId?: string;
  actionType: string;
  inputPreview: string;
  outputPreview: string;
  status: ToolExecutionStatus;
  riskLevel: RiskLevel;
  approvalRequired: boolean;
  approvalGateId?: string;
  error?: string;
  startedAt: string;
  completedAt?: string;
  durationMs?: number;
}

export interface ToolAccessDecision {
  id: string;
  toolId: string;
  toolName: string;
  agentName: string;
  requestedAction: string;
  decision: ToolAccessDecisionValue;
  reason: string;
  riskLevel: RiskLevel;
  createdAt: string;
}

export type AutonomousRunStatus = "idle" | "starting" | "running" | "paused" | "stopped" | "error";
export type AutonomousRunMode = "safe_autonomous" | "review_first" | "research_only" | "fallback_only";
export type AutonomousCycleStatus = "planned" | "running" | "paused_for_approval" | "completed" | "failed";
export type AutonomousCadence = "manual" | "each_run" | "hourly" | "daily" | "weekly";

export interface AutonomousRunState {
  id: string;
  status: AutonomousRunStatus;
  mode: AutonomousRunMode;
  startedAt?: string;
  stoppedAt?: string;
  lastCycleAt?: string;
  nextCycleAt?: string;
  activeCycleId?: string;
  summary: string;
  error?: string;
}

export interface AutonomousRunCycle {
  id: string;
  cycleNumber: number;
  status: AutonomousCycleStatus;
  startedAt: string;
  completedAt?: string;
  triggerType: "manual_run" | "scheduled" | "resumed";
  selectedDivisions: string[];
  missionsCreated: string[];
  stepsRun: number;
  approvalsCreated: string[];
  findingsSummary: string;
  nextRecommendedActions: string[];
  learningSummary: string;
  systemImprovementSummary: string;
  error?: string;
}

export interface AutonomousRoutine {
  id: string;
  name: string;
  description: string;
  division: string;
  enabled: boolean;
  priority: MissionPriority;
  cadence: AutonomousCadence;
  safeToAutoRun: boolean;
  requiresApproval: boolean;
  requiredTools: string[];
  assignedAgents: string[];
  lastRunAt?: string;
  nextRunAt?: string;
}

export type AutonomousRoutinePatch = Partial<Pick<AutonomousRoutine, "enabled" | "priority" | "cadence">>;

export interface OpenAIProviderSettings {
  id: string;
  enabled: boolean;
  defaultModel: string;
  alfonzoModel: string;
  criticModel: string;
  allowCloudForAlfonzo: boolean;
  allowCloudForCritic: boolean;
  allowCloudForSubAgents: boolean;
  monthlyBudgetLimit?: number;
  perRunBudgetLimit?: number;
  updatedAt: string;
}

export type OpenAIProviderSettingsPatch = Partial<Omit<OpenAIProviderSettings, "id" | "updatedAt">>;

export interface OpenAIProviderStatus {
  status: ProviderStatus;
  enabled: boolean;
  configured: boolean;
  apiKeyPresent: boolean;
  defaultModel: string;
  alfonzoModel: string;
  criticModel: string;
  detail: string;
  lastTestedAt?: string;
  lastDurationMs?: number;
  lastModel?: string;
  inputTokenEstimate?: number;
  outputTokenEstimate?: number;
  estimatedCostUsd?: number;
  errorCategory?: string;
}

export type MailProviderConnectionStatus = "not_configured" | "needs_auth" | "configured" | "connected" | "error" | "disabled";
export type MailImportance = "low" | "medium" | "high" | "unknown";
export type MailCategory = "work" | "lead" | "support" | "personal" | "finance" | "school" | "spam" | "other" | "unknown";
export type MailDraftStatus = "local_draft" | "provider_draft_created" | "needs_review" | "approved_to_send" | "sent" | "rejected" | "archived";
export type AdminTaskCategory = "email" | "follow_up" | "research" | "scheduling" | "document" | "project" | "finance" | "other";
export type AdminTaskStatus = "todo" | "in_progress" | "waiting_approval" | "completed" | "archived";

export interface MailProviderStatus {
  id: string;
  provider: "gmail" | "smtp" | "other";
  status: MailProviderConnectionStatus;
  connectedEmail?: string;
  scopes: string[];
  lastCheckedAt: string;
  error?: string;
  notes: string;
}

export interface MailMessageSummary {
  id: string;
  provider: "gmail" | "smtp" | "other";
  providerMessageId?: string;
  threadId?: string;
  fromName?: string;
  fromEmail?: string;
  subject: string;
  snippet: string;
  receivedAt?: string;
  labels: string[];
  importance: MailImportance;
  category: MailCategory;
  actionRequired: boolean;
  summary: string;
  sourceType: "gmail" | "manual" | "sample" | "imported";
  createdAt: string;
  updatedAt: string;
}

export interface GmailAuthUrlResponse {
  status: MailProviderConnectionStatus;
  authUrl?: string;
  blocker?: string;
  redirectUri: string;
  scopes: string[];
}

export interface GmailMessageDetail {
  id: string;
  summary: MailMessageSummary;
  bodyPreview: string;
  headers: Record<string, string>;
}

export interface MailDraft {
  id: string;
  providerDraftId?: string;
  relatedMessageId?: string;
  purpose: string;
  to: string;
  cc?: string;
  bcc?: string;
  subject: string;
  body: string;
  tone: string;
  status: MailDraftStatus;
  approvalRequired: boolean;
  approvalGateId?: string;
  createdByAgent: string;
  createdAt: string;
  updatedAt: string;
}

export type MailDraftCreate = Omit<MailDraft, "id" | "providerDraftId" | "approvalGateId" | "createdAt" | "updatedAt">;

export interface AdminTask {
  id: string;
  title: string;
  description: string;
  category: AdminTaskCategory | string;
  priority: MissionPriority;
  status: AdminTaskStatus | string;
  source: string;
  relatedMailDraftId?: string;
  relatedMessageId?: string;
  assignedAgent: string;
  approvalRequired: boolean;
  dueAt?: string;
  createdAt: string;
  updatedAt: string;
}

export type AdminTaskCreate = Omit<AdminTask, "id" | "createdAt" | "updatedAt">;

export interface MailWorkflowRun {
  id: string;
  goal: string;
  status: "queued" | "running" | "completed" | "failed";
  provider: "gmail" | "smtp" | "other";
  messagesReviewed: string[];
  draftsCreated: string[];
  tasksCreated: string[];
  approvalsCreated: string[];
  summary: string;
  createdAt: string;
  updatedAt: string;
}

export type EcommercePlatform = "etsy" | "printify" | "shopify" | "dropshipping" | "other";
export type EcommercePlatformFocus = "etsy" | "printify" | "shopify" | "dropshipping" | "all";
export type EcommerceSignalLevel = "low" | "medium" | "high" | "unknown";
export type EcommerceIdeaStatus = "idea" | "researching" | "validated" | "rejected" | "draft_ready" | "awaiting_approval" | "archived";
export type EcommerceSourceType = "placeholder" | "manual" | "imported" | "researched" | "model_generated";
export type EcommerceFeedbackType =
  | "good_idea"
  | "bad_idea"
  | "high_potential"
  | "too_competitive"
  | "too_risky"
  | "low_margin"
  | "wrong_niche"
  | "needs_more_research"
  | "draft_useful"
  | "draft_weak";

export interface EcommerceProductIdea {
  id: string;
  title: string;
  niche: string;
  productType: string;
  platformTargets: EcommercePlatform[];
  targetAudience: string;
  trendSignal: string;
  problemSolved: string;
  uniquenessAngle: string;
  estimatedDemand: EcommerceSignalLevel;
  competitionLevel: EcommerceSignalLevel;
  difficultyScore: number;
  opportunityScore: number;
  confidenceScore: number;
  riskLevel: RiskLevel;
  status: EcommerceIdeaStatus;
  sourceType: EcommerceSourceType;
  createdByAgent: string;
  createdAt: string;
  updatedAt: string;
}

export interface EcommerceNiche {
  id: string;
  name: string;
  description: string;
  targetAudience: string;
  trendSignals: string[];
  demandScore: number;
  competitionScore: number;
  profitabilityScore: number;
  difficultyScore: number;
  riskScore: number;
  overallScore: number;
  recommendedPlatforms: EcommercePlatform[];
  notes: string;
  createdAt: string;
  updatedAt: string;
}

export interface ProductConcept {
  id: string;
  productIdeaId?: string;
  title: string;
  productType: string;
  designDirection: string;
  mockupDescription: string;
  printifyProductSuggestion: string;
  variations: string[];
  targetAudience: string;
  valueProposition: string;
  status: "concept" | "needs_review" | "approved_to_prepare" | "rejected" | "archived";
  createdAt: string;
  updatedAt: string;
}

export interface ListingDraft {
  id: string;
  productIdeaId?: string;
  platform: EcommercePlatform;
  title: string;
  description: string;
  bulletPoints: string[];
  tags: string[];
  seoKeywords: string[];
  priceSuggestion: string;
  shippingNotes: string;
  imagePromptIdeas: string[];
  status: "draft" | "needs_review" | "approved_to_prepare" | "rejected" | "archived";
  approvalRequired: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface PricingAnalysis {
  id: string;
  productIdeaId?: string;
  platform: EcommercePlatform;
  estimatedCost: string;
  suggestedPrice: string;
  estimatedMargin: string;
  pricingTier: "budget" | "mid" | "premium" | "unknown";
  assumptions: string[];
  reasoning: string;
  createdAt: string;
  updatedAt: string;
}

export interface IPRiskReview {
  id: string;
  productIdeaId?: string;
  listingDraftId?: string;
  riskLevel: RiskLevel | "unknown";
  flaggedTerms: string[];
  concerns: string[];
  recommendation: string;
  disclaimer: string;
  createdAt: string;
  updatedAt: string;
}

export interface EcommerceWorkflowRun {
  id: string;
  goal: string;
  platformFocus: EcommercePlatformFocus;
  niche?: string;
  status: "queued" | "running" | "completed" | "failed";
  generatedIdeas: string[];
  selectedIdeas: string[];
  summary: string;
  approvalGateIds: string[];
  createdAt: string;
  updatedAt: string;
}

export interface EcommerceFeedback {
  id: string;
  relatedIdeaId?: string;
  relatedListingDraftId?: string;
  feedbackType: EcommerceFeedbackType;
  notes?: string;
  createdAt: string;
}

export interface ModelRouteDecision {
  id: string;
  agentName: string;
  taskType: string;
  selectedProvider: string;
  selectedModel: string;
  executionMode: ExecutionMode;
  reason: string;
  fallbackUsed: boolean;
  estimatedCostLevel: CostSensitivity;
  riskLevel: RiskLevel;
  settingInfluence?: string;
  providerHealthAtDecision?: string;
  modelAvailabilityAtDecision?: string;
  timeoutSeconds?: number;
  expectedSpeed?: "fast" | "moderate" | "slow" | "very_slow" | "unknown";
  expectedQuality?: "low" | "medium" | "high" | "unknown";
  warning?: string;
  modelRole?: ModelRoleName;
  costDecision?: string;
  estimatedCostUsd?: number;
  fallbackReason?: string;
  roleConfigInfluence?: string;
  costGovernanceInfluence?: string;
  createdAt: string;
}

export interface OllamaModelInfo {
  name: string;
  size?: number;
  modifiedAt?: string;
  provider?: string;
  modelName?: string;
  status?: ProviderStatus;
  sizeCategory?: "tiny" | "small" | "medium" | "large" | "unknown";
  estimatedSpeed?: "fast" | "moderate" | "slow" | "very_slow" | "unknown";
  recommendedFor?: string[];
  notRecommendedFor?: string[];
  localHardwareFit?: "excellent" | "good" | "acceptable" | "poor" | "unknown";
  lastBenchmarkedAt?: string;
  lastBenchmarkDurationMs?: number;
  lastBenchmarkSuccess?: boolean;
  notes?: string;
}

export interface OllamaHealth {
  status: ProviderStatus;
  baseUrl: string;
  available: boolean;
  models: OllamaModelInfo[];
  detail: string;
}

export interface AgentExecutionResult {
  id: string;
  agentName: string;
  division: string;
  taskType: string;
  input: Record<string, unknown>;
  inputPreview?: string;
  output: Record<string, unknown>;
  outputPreview?: string;
  executionMode: ExecutionMode;
  selectedProvider: string;
  selectedModel: string;
  fallbackUsed: boolean;
  fallbackReason?: string;
  routeReason: string;
  settingInfluence?: string;
  startedAt: string;
  completedAt?: string;
  durationMs?: number;
  timeoutSeconds?: number;
  modelRole?: ModelRoleName;
  costDecision?: string;
  estimatedCostUsd?: number;
  usageLedgerEntryId?: string;
  status: "completed" | "failed" | "timed_out" | "fallback_completed";
  missionPlanId?: string;
  missionStepId?: string;
  error?: string;
  createdAt?: string;
}

export interface ExecutionSettings {
  id: string;
  mode: ExecutionModeSetting;
  defaultProvider: string;
  defaultModel: string;
  alfonzoProvider: string;
  alfonzoModel: string;
  criticProvider: string;
  criticModel: string;
  researchProvider: string;
  researchModel: string;
  draftingProvider: string;
  draftingModel: string;
  operationalProvider: string;
  operationalModel: string;
  codingProvider: string;
  codingModel: string;
  alfonzoCloudModel: string;
  criticCloudModel: string;
  fallbackLocalModel: string;
  enableRealModelForAlfonzo: boolean;
  enableRealModelForCritic: boolean;
  enableRealModelForResearchAgents: boolean;
  enableRealModelForDraftingAgents: boolean;
  enableRealModelForOperationalAgents: boolean;
  enableRealModelForCodingAgents: boolean;
  enableFallbackOnTimeout: boolean;
  enableFallbackOnProviderError: boolean;
  enableFallbackOnModelMissing: boolean;
  enableExecutionLogging: boolean;
  enableOutputPreviewStorage: boolean;
  alfonzoTimeoutSeconds: number;
  criticTimeoutSeconds: number;
  researchTimeoutSeconds: number;
  draftingTimeoutSeconds: number;
  operationalTimeoutSeconds: number;
  codingTimeoutSeconds: number;
  maxConcurrentExecutions: number;
  maxPromptCharacters: number;
  maxOutputCharacters: number;
  updatedAt: string;
}

export type ExecutionSettingsPatch = Partial<Omit<ExecutionSettings, "id" | "updatedAt">>;

export interface ExecutionStatus {
  currentMode: ExecutionModeSetting;
  backendConnected: boolean;
  databaseConnected: boolean;
  schemaVersion?: number;
  databaseWarningCount: number;
  ollamaConnected: boolean;
  availableOllamaModels: OllamaModelInfo[];
  configuredProviders: ModelProvider[];
  activeExecutions: number;
  recentRealModelCount: number;
  recentFallbackCount: number;
  recentTimeoutCount: number;
  recentFailureCount: number;
  averageExecutionDurationMs?: number;
  lastExecutionAt?: string;
  recommendedMode: ExecutionModeSetting;
  recommendedChanges: string[];
  warnings: string[];
  healthSummary: string;
}

export interface AlfonzoStatus {
  currentExecutionMode: ExecutionMode;
  selectedProvider: string;
  selectedModel: string;
  providerHealth: ProviderStatus;
  realModelEnabled: boolean;
  fallbackActive: boolean;
  fallbackReason?: string;
  lastExecutionMode?: ExecutionMode;
  lastExecutionDurationMs?: number;
  lastError?: string;
  cloudAllowed: boolean;
  localAllowed: boolean;
  currentMode: ExecutionModeSetting;
  routeReason: string;
  settingInfluence?: string;
  recommendedAction: string;
  updatedAt: string;
}

export type ModelRoleName =
  | "alfonzo_executive"
  | "critic_risk"
  | "research"
  | "drafting"
  | "classification"
  | "summarization"
  | "ecommerce_ideation"
  | "mail_drafting"
  | "code_review_planning"
  | "fallback";

export interface ModelRoleConfig {
  id: string;
  roleName: ModelRoleName;
  primaryProvider: string;
  primaryModel: string;
  secondaryProvider: string;
  secondaryModel: string;
  fallbackProvider: string;
  fallbackModel: string;
  maxInputCharacters: number;
  maxOutputCharacters: number;
  temperature: number;
  reasoningLevel?: string;
  enabled: boolean;
  notes: string;
  updatedAt: string;
}

export type ModelRoleConfigPatch = Partial<
  Pick<
    ModelRoleConfig,
    | "primaryProvider"
    | "primaryModel"
    | "secondaryProvider"
    | "secondaryModel"
    | "fallbackProvider"
    | "fallbackModel"
    | "maxInputCharacters"
    | "maxOutputCharacters"
    | "temperature"
    | "reasoningLevel"
    | "enabled"
    | "notes"
  >
>;

export interface CostGovernanceSettings {
  id: string;
  enabled: boolean;
  monthlyBudgetUsd: number;
  dailyBudgetUsd: number;
  perRunBudgetUsd: number;
  perCycleBudgetUsd: number;
  warnAtPercent: number;
  pauseAtPercent: number;
  allowOverrideWithApproval: boolean;
  hardStopWhenExceeded: boolean;
  resetDayOfMonth: number;
  updatedAt: string;
}

export type CostGovernanceSettingsPatch = Partial<Omit<CostGovernanceSettings, "id" | "updatedAt">>;

export interface UsageLedgerEntry {
  id: string;
  provider: string;
  model: string;
  agentName: string;
  division: string;
  taskType: string;
  missionPlanId?: string;
  missionStepId?: string;
  runCycleId?: string;
  inputTokenEstimate: number;
  outputTokenEstimate: number;
  totalTokenEstimate: number;
  estimatedCostUsd?: number;
  actualCostUsd?: number;
  durationMs?: number;
  status: string;
  createdAt: string;
}

export interface CostDecision {
  id: string;
  requestedProvider: string;
  requestedModel: string;
  agentName: string;
  taskType: string;
  estimatedCostUsd?: number;
  budgetRemainingDaily?: number;
  budgetRemainingMonthly?: number;
  decision: "allowed" | "allowed_with_warning" | "blocked_budget_exceeded" | "approval_required";
  reason: string;
  createdAt: string;
}

export interface CostSummary {
  dailyEstimatedUsd: number;
  monthlyEstimatedUsd: number;
  dailyBudgetUsd: number;
  monthlyBudgetUsd: number;
  dailyRemainingUsd: number;
  monthlyRemainingUsd: number;
  recentUsageCount: number;
  recentDecisions: CostDecision[];
  warnings: string[];
}

export interface ModelPricingConfig {
  id: string;
  provider: string;
  model: string;
  inputPricePerMillionTokens?: number;
  outputPricePerMillionTokens?: number;
  notes: string;
  updatedAt: string;
}

export type ModelPricingConfigPatch = Partial<Pick<ModelPricingConfig, "inputPricePerMillionTokens" | "outputPricePerMillionTokens" | "notes">>;

export interface RealDataSettings {
  id: string;
  mode: "placeholder_allowed" | "real_preferred" | "real_only_when_configured" | "no_placeholder";
  allowSampleData: boolean;
  allowPlaceholderLeads: boolean;
  allowPlaceholderEcommerceIdeas: boolean;
  allowSampleMail: boolean;
  requireSourceLabels: boolean;
  updatedAt: string;
}

export type RealDataSettingsPatch = Partial<Omit<RealDataSettings, "id" | "updatedAt">>;

export interface LiveOperationsSettings {
  id: string;
  mode: "development" | "guided_live" | "live_safe" | "live_pilot" | "paused";
  requireOpenAIForAlfonzo: boolean;
  allowEmergencyFallback: boolean;
  allowPlaceholderData: boolean;
  requireApprovalForExternalActions: boolean;
  requireApprovalForPaidActions: boolean;
  requireApprovalForDestructiveActions: boolean;
  defaultLogView: "recent_work" | "approvals" | "agent_activity" | "system_health";
  maxCloudCallsPerRun: number;
  maxCloudCallsPerCycle: number;
  requireCostPreviewBeforeRun: boolean;
  preferCompactPrompts: boolean;
  enablePromptCompression: boolean;
  enableCloudForSubAgents: boolean;
  cloudSubAgentAllowlist: string[];
  updatedAt: string;
}

export type LiveOperationsSettingsPatch = Partial<Omit<LiveOperationsSettings, "id" | "updatedAt">>;

export interface LiveRunCostPreviewRequest {
  selectedRoutines?: string[];
  command?: string;
  goal?: string;
  mode?: LiveOperationsSettings["mode"];
}

export interface LiveRunCostPreview {
  projectedCloudCalls: number;
  projectedLocalFallbackCalls: number;
  estimatedInputTokens: number;
  estimatedOutputTokens: number;
  estimatedCostMinUsd?: number;
  estimatedCostMaxUsd?: number;
  budgetRemainingDaily?: number;
  budgetRemainingMonthly?: number;
  willRun: boolean;
  blockers: string[];
  warnings: string[];
  recommendation: string;
  modelsExpected: string[];
}

export interface LiveAlfonzoTestResult {
  status: string;
  message: string;
  execution?: AgentExecutionResult;
  providerStatus?: OpenAIProviderStatus;
  estimatedCostUsd?: number;
  recommendedAction: string;
}

export interface LiveOperationsStatus {
  alfonzoLiveStatus: string;
  selectedAlfonzoProvider: string;
  selectedAlfonzoModel: string;
  openaiConfigured: boolean;
  openaiEnabled: boolean;
  costGovernanceReady: boolean;
  budgetRemaining?: number;
  realDataMode: string;
  placeholderAllowed: boolean;
  pendingApprovalCount: number;
  connectedToolCount: number;
  blockedToolCount: number;
  readyForLiveSafeRun: boolean;
  blockers: string[];
  warnings: string[];
  recommendedNextActions: string[];
}

export interface SourceReadinessItem {
  division: string;
  liveReadinessScore: number;
  realDataStatus: string;
  connectedTools: string[];
  missingTools: string[];
  placeholderAllowed: boolean;
  placeholderRecordsCount: number;
  realRecordsCount: number;
  nextConnectorNeeded: string;
  currentBlockers: string[];
  approvalRules: string[];
}

export type AgentWorkspaceStatus = "idle" | "queued" | "working" | "waiting_on_tool" | "waiting_on_agent" | "blocked" | "needs_approval" | "completed" | "failed";
export type AgentWorkspaceEventType = "assigned" | "started" | "tool_used" | "model_called" | "drafted" | "tested" | "reviewed" | "blocked" | "approval_requested" | "completed" | "failed" | "learned";
export type AgentArtifactStatus = "draft" | "reviewed" | "approved" | "rejected" | "archived";
export type AgentArtifactType = "research_summary" | "lead_list" | "website_audit" | "website_brief" | "landing_page_draft" | "social_media_plan" | "offer_strategy" | "outreach_draft" | "qa_report" | "risk_review" | "inbox_summary" | "action_item_list" | "admin_task_list" | "alfonzo_review" | "learning_summary" | "ecommerce_listing_draft" | "mail_draft" | "codebase_improvement_plan" | "other";

export interface AgentWorkspace {
  id: string;
  agentName: string;
  division: string;
  role: string;
  status: AgentWorkspaceStatus;
  currentMissionPlanId?: string;
  currentMissionStepId?: string;
  currentTaskSummary?: string;
  lastActivityAt: string;
  totalTasksCompleted: number;
  totalTasksFailed: number;
  totalApprovalsRequested: number;
  totalLearningNotesCreated: number;
  xp: number;
  level: number;
  reliabilityScore: number;
  usefulnessScore: number;
  notes: string;
}

export interface AgentWorkspaceEvent {
  id: string;
  workspaceId: string;
  agentName: string;
  division: string;
  eventType: AgentWorkspaceEventType;
  title: string;
  description: string;
  relatedMissionPlanId?: string;
  relatedMissionStepId?: string;
  relatedToolExecutionId?: string;
  relatedApprovalGateId?: string;
  createdAt: string;
}

export interface AgentArtifact {
  id: string;
  agentName: string;
  division: string;
  artifactType: AgentArtifactType;
  title: string;
  content: string;
  sourceType: "real" | "manual" | "imported" | "model_generated" | "placeholder" | "sample";
  status: AgentArtifactStatus;
  relatedLeadId?: string;
  relatedMissionPlanId?: string;
  relatedMissionStepId?: string;
  createdAt: string;
  updatedAt: string;
}

export type AgentArtifactPatch = Partial<Pick<AgentArtifact, "title" | "content" | "sourceType" | "status">>;

export interface WorkflowTemplateStep {
  id: string;
  templateId: string;
  stepNumber: number;
  title: string;
  assignedAgent: string;
  stepType: "research" | "analyze" | "draft" | "build_local" | "test" | "review" | "approval" | "external_action_blocked" | "learning";
  requiredTools: string[];
  outputArtifactType?: AgentArtifactType;
  approvalRequired: boolean;
  safeToAutoRun: boolean;
  successCriteria: string[];
  failureHandling: string;
}

export interface WorkflowTemplate {
  id: string;
  name: string;
  division: string;
  description: string;
  enabled: boolean;
  defaultPriority: MissionPriority;
  riskLevel: RiskLevel;
  requiredAgents: string[];
  requiredTools: string[];
  steps: WorkflowTemplateStep[];
  approvalRules: string[];
  successCriteria: string[];
  createdAt: string;
  updatedAt: string;
}

export interface WorkflowStartRequest {
  goal?: string;
  city?: "Jacksonville" | "Tallahassee" | "Orlando" | "Tampa" | "all";
  category?: string;
  maxLeads?: number;
  mode?: "placeholder" | "manual" | "imported" | "live_researched";
}

export interface EndToEndWorkflowRun {
  id: string;
  templateId: string;
  name: string;
  division: string;
  status: "planned" | "running" | "paused_for_approval" | "completed" | "failed";
  startedAt: string;
  completedAt?: string;
  artifactsCreated: string[];
  approvalsCreated: string[];
  summary: string;
  learningSummary: string;
  stepResults: Array<Record<string, unknown>>;
}

export interface OperationsActivitySummary {
  generatedAt: string;
  completedCycles: number;
  recentAgentExecutions: number;
  recentToolExecutions: number;
  pendingApprovals: number;
  failedExecutions: number;
  estimatedCostToday: number;
  placeholderRecords: number;
  realRecords: number;
  highlights: string[];
  warnings: string[];
}

export interface OpenAIKeychainStatus {
  supported: boolean;
  stored: boolean;
  source: "environment" | "keychain" | "none";
  detail: string;
}

export interface SchemaMigrationRecord {
  id: string;
  name: string;
  appliedAt: string;
}

export interface DatabaseStatus {
  databaseConnected: boolean;
  databasePath: string;
  schemaVersion: number;
  appliedMigrations: SchemaMigrationRecord[];
  pendingMigrations: string[];
  tableCount: number;
  recordCounts: Record<string, number>;
  databaseSizeBytes: number;
  lastInitializedAt?: string;
  lastBackup?: BackupResponse;
  warnings: string[];
}

export interface BackupResponse {
  success: boolean;
  backupPath: string;
  createdAt: string;
  sizeBytes: number;
}

export interface IntegrityCheckResponse {
  summaryStatus: "healthy" | "warnings" | "errors";
  orphanedMissionSteps: string[];
  orphanedApprovalGates: string[];
  orphanedRouteDecisions: string[];
  invalidReferences: string[];
  duplicateSeedRecords: string[];
  missingRequiredDefaults: string[];
  warnings: string[];
}

export interface SystemExportResponse {
  metadata: Record<string, unknown>;
  exportedAt: string;
  schemaVersion: number;
}

export interface ExecutionOptimizationRecommendation {
  id: string;
  title: string;
  recommendation: string;
  reason: string;
  priority: RiskLevel;
  relatedAgent?: string;
  relatedProvider?: string;
  relatedModel?: string;
  relatedSetting?: string;
  expectedImpact: "speed" | "quality" | "reliability" | "cost" | "privacy" | "stability";
  createdAt: string;
}

export interface OllamaBenchmarkResult {
  provider: string;
  model: string;
  durationMs?: number;
  success: boolean;
  outputPreview: string;
  error?: string;
  errorCategory?: string;
  promptCharacters: number;
  outputCharacters: number;
  recommendation: string;
  createdAt: string;
}

export type AgentFeedbackRating = "excellent" | "useful" | "not_useful" | "wrong" | "risky" | "low_quality";
export type MissionFeedbackRating = "excellent" | "useful" | "not_useful" | "failed" | "too_manual" | "too_risky";
export type LeadFeedbackType = "good_lead" | "bad_lead" | "contact_later" | "high_potential" | "low_budget" | "bad_fit" | "wrong_category" | "duplicate" | "too_risky" | "not_enough_info";
export type RecommendationDecision = "accepted" | "rejected" | "modified" | "ignored";
export type RouteFeedbackRating = "good_route" | "bad_route" | "too_expensive" | "too_weak" | "too_slow" | "failed";

export interface AgentFeedback {
  id: string;
  agentName: string;
  division: string;
  missionPlanId?: string;
  missionStepId?: string;
  relatedLeadId?: string;
  relatedRouteDecisionId?: string;
  rating: AgentFeedbackRating;
  feedbackText?: string;
  createdAt: string;
}

export interface MissionFeedback {
  id: string;
  missionPlanId: string;
  rating: MissionFeedbackRating;
  feedbackText?: string;
  createdAt: string;
}

export interface LeadFeedback {
  id: string;
  leadId: string;
  feedbackType: LeadFeedbackType;
  notes?: string;
  createdAt: string;
}

export interface RecommendationFeedback {
  id: string;
  recommendationText: string;
  userDecision: RecommendationDecision;
  relatedLeadId?: string;
  relatedMissionPlanId?: string;
  relatedOpportunityId?: string;
  reason?: string;
  createdAt: string;
}

export interface RouteFeedback {
  id: string;
  routeDecisionId: string;
  agentName: string;
  selectedProvider: string;
  selectedModel: string;
  taskType: string;
  rating: RouteFeedbackRating;
  notes?: string;
  createdAt: string;
}

export interface LearningInsight {
  id: string;
  title: string;
  insight: string;
  relatedDivision?: string;
  relatedAgent?: string;
  relatedCity?: string;
  relatedCategory?: string;
  sourceType: "feedback" | "lead_outcomes" | "mission_results" | "agent_performance" | "route_performance" | "scoring_pattern" | "boss_agent_review";
  confidence: number;
  impactScore: number;
  recommendedAction: string;
  sourceQuality?: "high" | "medium" | "low";
  basedOnRealData?: boolean;
  sampleDataInfluence?: string;
  confidenceReason?: string;
  createdAt: string;
}

export interface ScoringAdjustment {
  id: string;
  division?: string;
  city?: string;
  category?: string;
  agentName?: string;
  factorName: string;
  adjustmentValue: number;
  reason: string;
  confidence: number;
  active: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface AgentPerformanceSummary {
  id: string;
  agentName: string;
  division: string;
  totalTasks: number;
  successfulTasks: number;
  failedTasks: number;
  usefulFeedbackCount: number;
  negativeFeedbackCount: number;
  averageQualityScore: number;
  commonIssues: string[];
  strengths: string[];
  recommendedChanges: string[];
  updatedAt: string;
}

export type SlackProviderState = "not_configured" | "configured" | "connected" | "auth_error" | "missing_scope" | "error" | "disabled";
export type SlackEventImportance = "low" | "normal" | "important" | "critical";
export type SlackChannelPurpose =
  | "alfonzo_command"
  | "agent_activity"
  | "approvals"
  | "local_business"
  | "mail_admin"
  | "ecommerce"
  | "system_alerts"
  | "kanban";
export type SlackMessageStatus = "sent" | "received" | "failed";
export type SlackCommandStatus = "received" | "processed" | "blocked" | "failed";
export type KanbanCardStatus = "todo" | "in_progress" | "review" | "blocked" | "done";

export interface SlackProviderStatus {
  id: string;
  status: SlackProviderState;
  workspaceName?: string;
  botUserId?: string;
  botTokenDetected: boolean;
  appTokenDetected: boolean;
  signingSecretDetected: boolean;
  socketModeEnabled: boolean;
  socketModeConnected: boolean;
  lastCheckedAt: string;
  error?: string;
  setupChecklist: Record<string, boolean>;
}

export interface SlackChannel {
  id: string;
  name: string;
  isPrivate: boolean;
  isMember: boolean;
}

export interface SlackSocketStatus {
  enabled: boolean;
  configured: boolean;
  connected: boolean;
  status: string;
  detail: string;
}

export interface SlackChannelMapping {
  id: string;
  channelPurpose: SlackChannelPurpose;
  slackChannelId: string;
  slackChannelName: string;
  enabled: boolean;
  postAgentUpdates: boolean;
  postApprovals: boolean;
  postErrors: boolean;
  postWorkflowSummaries: boolean;
  minimumImportance: SlackEventImportance;
  ingestCommands: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface SlackChannelMappingCreate {
  channelPurpose: SlackChannelPurpose;
  slackChannelId: string;
  slackChannelName: string;
  enabled: boolean;
  postAgentUpdates: boolean;
  postApprovals: boolean;
  postErrors?: boolean;
  postWorkflowSummaries?: boolean;
  minimumImportance?: SlackEventImportance;
  ingestCommands: boolean;
}

export interface SlackMessageRecord {
  id: string;
  slackChannelId: string;
  slackChannelName: string;
  slackMessageTs?: string;
  internalMessageId?: string;
  relatedAgentName?: string;
  relatedWorkflowRunId?: string;
  relatedApprovalGateId?: string;
  messageType: string;
  importance: SlackEventImportance;
  direction: "outbound" | "inbound";
  status: SlackMessageStatus;
  preview: string;
  createdAt: string;
}

export interface SlackCommandRecord {
  id: string;
  channelId: string;
  userId: string;
  text: string;
  commandType: "alfonzo_command" | "agent_question" | "approval_response" | "workflow_request" | "unknown";
  status: SlackCommandStatus;
  relatedWorkflowRunId?: string;
  relatedApprovalGateId?: string;
  responseSummary?: string;
  createdAt: string;
}

export interface KanbanBoard {
  id: string;
  name: string;
  division: string;
  source: "internal" | "slack";
  slackChannelId?: string;
  enabled: boolean;
  createdAt: string;
  updatedAt: string;
}

export interface KanbanCard {
  id: string;
  boardId: string;
  title: string;
  description: string;
  status: KanbanCardStatus;
  assignedAgent?: string;
  priority: MissionPriority;
  relatedWorkflowRunId?: string;
  relatedArtifactId?: string;
  relatedApprovalGateId?: string;
  slackThreadTs?: string;
  lastSyncedToSlackAt?: string;
  createdAt: string;
  updatedAt: string;
}

export interface KanbanCardCreate {
  title: string;
  description?: string;
  status?: KanbanCardStatus;
  assignedAgent?: string;
  priority?: MissionPriority;
  relatedWorkflowRunId?: string;
  relatedArtifactId?: string;
  relatedApprovalGateId?: string;
}

export interface OperationsLiveSummary {
  generatedAt: string;
  currentRunState: Record<string, unknown>;
  activeWorkflows: Array<Record<string, unknown>>;
  activeAgents: Array<Record<string, unknown>>;
  recentArtifacts: Array<Record<string, unknown>>;
  pendingApprovals: Array<Record<string, unknown>>;
  kanbanStatus: Record<string, unknown>;
  slackSyncStatus: Record<string, unknown>;
  gmailStatus: Record<string, unknown>;
  openAIStatus: Record<string, unknown>;
  budgetStatus: Record<string, unknown>;
  toolReadinessHighlights: Record<string, unknown>;
  errors: string[];
  warnings: string[];
  recommendedOperatorActions: string[];
}

export interface ProductionReadinessStatus {
  generatedAt: string;
  backendHealthy: boolean;
  databaseHealthy: boolean;
  migrationsCurrent: boolean;
  openAIConfigured: boolean;
  costGovernanceConfigured: boolean;
  gmailConfigured: boolean;
  slackConfigured: boolean;
  approvalConsoleReady: boolean;
  liveOperationsMode: string;
  secretsSafe: boolean;
  localRuntimePathsIgnored: boolean;
  unresolvedCriticalWarnings: string[];
  deploymentBlockers: string[];
  recommendedNextSteps: string[];
}
