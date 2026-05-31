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
export type ExecutionMode = "real_model" | "deterministic_fallback" | "placeholder" | "failed";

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
  executionResultId?: string;
  routeReason?: string;
  error?: string;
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
export type ProviderStatus = "connected" | "disconnected" | "not_configured";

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
  createdAt: string;
}

export interface OllamaModelInfo {
  name: string;
  size?: number;
  modifiedAt?: string;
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
  output: Record<string, unknown>;
  executionMode: ExecutionMode;
  selectedProvider: string;
  selectedModel: string;
  fallbackUsed: boolean;
  routeReason: string;
  startedAt: string;
  completedAt?: string;
  status: "completed" | "failed";
  missionPlanId?: string;
  missionStepId?: string;
  error?: string;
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
