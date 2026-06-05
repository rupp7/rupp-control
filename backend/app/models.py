from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


AgentStatus = Literal["idle", "queued", "running", "blocked", "needs approval", "completed", "failed"]
MissionStatus = Literal["queued", "running", "needs approval", "approved", "rejected", "completed", "failed"]
MissionPriority = Literal["low", "medium", "high", "critical"]
MissionCategory = Literal[
    "research",
    "coding",
    "ecommerce",
    "finance",
    "news",
    "automation",
    "local_business",
    "planning",
    "other",
]
RiskLevel = Literal["low", "medium", "high", "critical"]
LeadStatus = Literal[
    "discovered",
    "researching",
    "audited",
    "offer_ready",
    "outreach_drafted",
    "awaiting_approval",
    "approved_to_contact",
    "contacted",
    "replied",
    "rejected",
    "archived",
]
ApprovalRequirement = Literal[
    "none",
    "draft_only",
    "approval_required_before_contact",
    "approval_required_before_spend",
]
OpportunityCategory = Literal[
    "local SEO",
    "social media marketing",
    "website redesign",
    "automation",
    "AI chatbot",
    "review management",
    "e-commerce",
    "content creation",
    "other",
]
ResearchSourceKind = Literal["rss", "manual", "placeholder"]
ResearchRunStatus = Literal["queued", "running", "completed", "failed"]
FloridaCity = Literal["Jacksonville", "Tallahassee", "Orlando", "Tampa"]
WebsiteStatus = Literal["present", "missing", "unknown", "broken"]
PresenceStrength = Literal["strong", "average", "weak", "missing", "unknown"]
QualityStatus = Literal["strong", "average", "weak", "missing"]
EstimatedValue = Literal["low", "medium", "high", "unknown"]
LeadSourceType = Literal["placeholder", "manual", "imported", "live_researched"]
AuditStatus = Literal["queued", "running", "completed", "failed"]
OutcomeType = Literal["approved", "rejected", "contacted", "replied", "converted", "archived", "no_response"]
MissionPlanStatus = Literal["planned", "running", "paused_for_approval", "completed", "failed"]
MissionStepStatus = Literal["queued", "running", "completed", "failed", "skipped", "blocked", "awaiting_approval"]
ApprovalGateStatus = Literal["pending", "approved", "rejected"]
AgentTaskStatus = Literal["queued", "running", "completed", "failed", "blocked"]
AutonomyLevel = Literal["manual", "assisted", "autonomous_safe_only", "approval_required", "disabled"]
CostSensitivity = Literal["low", "medium", "high"]
ModelProviderType = Literal["local", "cloud", "coding_agent", "workflow_engine"]
ProviderStatus = Literal["connected", "configured", "enabled", "disabled", "disconnected", "not_configured", "unavailable", "error"]
DivisionStatus = Literal["active", "idle", "needs_setup", "disabled"]
ExecutionMode = Literal[
    "real_model",
    "openai_live",
    "ollama_local",
    "deterministic_fallback",
    "deterministic_emergency_fallback",
    "placeholder",
    "failed",
    "blocked_missing_provider",
    "blocked_cost_governance",
    "blocked_real_data_required",
]
ExecutionModeSetting = Literal["economy", "balanced", "high_intelligence", "local_only", "fallback_only", "custom"]
AgentExecutionStatus = Literal["completed", "failed", "timed_out", "fallback_completed"]
ModelSizeCategory = Literal["tiny", "small", "medium", "large", "unknown"]
EstimatedSpeed = Literal["fast", "moderate", "slow", "very_slow", "unknown"]
HardwareFit = Literal["excellent", "good", "acceptable", "poor", "unknown"]
ExpectedQuality = Literal["low", "medium", "high", "unknown"]
RecommendationPriority = Literal["low", "medium", "high", "critical"]
AgentWorkspaceStatus = Literal["idle", "queued", "working", "waiting_on_tool", "waiting_on_agent", "blocked", "needs_approval", "completed", "failed"]
AgentWorkspaceEventType = Literal["assigned", "started", "tool_used", "model_called", "drafted", "tested", "reviewed", "blocked", "approval_requested", "completed", "failed", "learned"]
AgentArtifactType = Literal[
    "research_summary",
    "lead_list",
    "website_audit",
    "website_brief",
    "landing_page_draft",
    "social_media_plan",
    "offer_strategy",
    "outreach_draft",
    "qa_report",
    "risk_review",
    "inbox_summary",
    "action_item_list",
    "admin_task_list",
    "alfonzo_review",
    "learning_summary",
    "ecommerce_listing_draft",
    "mail_draft",
    "codebase_improvement_plan",
    "other",
]
ArtifactSourceType = Literal["real", "manual", "imported", "model_generated", "placeholder", "sample"]
ArtifactStatus = Literal["draft", "reviewed", "approved", "rejected", "archived"]
WorkflowStepType = Literal["research", "analyze", "draft", "build_local", "test", "review", "approval", "external_action_blocked", "learning"]
WorkflowRunStatus = Literal["planned", "running", "paused_for_approval", "completed", "failed"]
RecommendationImpact = Literal["speed", "quality", "reliability", "cost", "privacy", "stability"]
IntegrityStatus = Literal["healthy", "warnings", "errors"]
AgentFeedbackRating = Literal["excellent", "useful", "not_useful", "wrong", "risky", "low_quality"]
MissionFeedbackRating = Literal["excellent", "useful", "not_useful", "failed", "too_manual", "too_risky"]
LeadFeedbackType = Literal["good_lead", "bad_lead", "contact_later", "high_potential", "low_budget", "bad_fit", "wrong_category", "duplicate", "too_risky", "not_enough_info"]
RecommendationDecision = Literal["accepted", "rejected", "modified", "ignored"]
RouteFeedbackRating = Literal["good_route", "bad_route", "too_expensive", "too_weak", "too_slow", "failed"]
LearningSourceType = Literal["feedback", "lead_outcomes", "mission_results", "agent_performance", "route_performance", "scoring_pattern", "boss_agent_review"]
ToolStatus = Literal["available", "connected", "disconnected", "not_configured", "disabled", "error"]
ToolAutonomyLevel = Literal["autonomous_safe", "approval_required", "manual_only", "disabled"]
ToolExecutionStatus = Literal["completed", "failed", "blocked", "approval_required"]
ToolAccessDecisionValue = Literal["allowed", "blocked", "approval_required"]
SlackProviderState = Literal["not_configured", "configured", "connected", "auth_error", "missing_scope", "error", "disabled"]
SlackChannelPurpose = Literal[
    "alfonzo_command",
    "agent_activity",
    "approvals",
    "local_business",
    "mail_admin",
    "ecommerce",
    "system_alerts",
    "kanban",
]
SlackMessageDirection = Literal["outbound", "inbound"]
SlackMessageStatus = Literal["sent", "received", "failed"]
SlackCommandType = Literal["alfonzo_command", "agent_question", "approval_response", "workflow_request", "unknown"]
SlackCommandStatus = Literal["received", "processed", "blocked", "failed"]
SlackEventImportance = Literal["low", "normal", "important", "critical"]
KanbanSource = Literal["internal", "slack"]
KanbanCardStatus = Literal["todo", "in_progress", "review", "blocked", "done"]
AutonomousRunStatus = Literal["idle", "starting", "running", "paused", "stopped", "error"]
AutonomousRunMode = Literal["safe_autonomous", "review_first", "research_only", "fallback_only"]
AutonomousCycleStatus = Literal["planned", "running", "paused_for_approval", "completed", "failed"]
AutonomousTriggerType = Literal["manual_run", "scheduled", "resumed"]
AutonomousCadence = Literal["manual", "each_run", "hourly", "daily", "weekly"]
MailDraftStatus = Literal["draft", "needs_review", "approved_to_send", "sent", "rejected"]
MailProviderKind = Literal["gmail", "smtp", "other"]
MailProviderConnectionStatus = Literal["not_configured", "needs_auth", "configured", "connected", "error", "disabled"]
MailImportance = Literal["low", "medium", "high", "unknown"]
MailCategory = Literal["work", "lead", "support", "personal", "finance", "school", "spam", "other", "unknown"]
MailDraftStatusV2 = Literal["local_draft", "provider_draft_created", "needs_review", "approved_to_send", "sent", "rejected", "archived"]
AdminTaskCategory = Literal["email", "follow_up", "research", "scheduling", "document", "project", "finance", "other"]
AdminTaskStatus = Literal["todo", "in_progress", "waiting_approval", "completed", "archived"]
EcommercePlatform = Literal["etsy", "printify", "shopify", "dropshipping", "other"]
EcommercePlatformFocus = Literal["etsy", "printify", "shopify", "dropshipping", "all"]
EcommerceSignalLevel = Literal["low", "medium", "high", "unknown"]
EcommerceIdeaStatus = Literal["idea", "researching", "validated", "rejected", "draft_ready", "awaiting_approval", "archived"]
EcommerceSourceType = Literal["placeholder", "manual", "imported", "researched", "model_generated"]
ProductConceptStatus = Literal["concept", "needs_review", "approved_to_prepare", "rejected", "archived"]
ListingDraftStatus = Literal["draft", "needs_review", "approved_to_prepare", "rejected", "archived"]
PricingTier = Literal["budget", "mid", "premium", "unknown"]
EcommerceFeedbackType = Literal[
    "good_idea",
    "bad_idea",
    "high_potential",
    "too_competitive",
    "too_risky",
    "low_margin",
    "wrong_niche",
    "needs_more_research",
    "draft_useful",
    "draft_weak",
]


class Agent(BaseModel):
    id: str
    name: str
    role: str
    status: AgentStatus = "idle"
    currentMission: Optional[str] = None
    lastActivity: str
    capabilityTags: List[str]


class MissionCreate(BaseModel):
    title: str
    description: str
    priority: MissionPriority = "medium"
    assignedAgentId: str
    category: MissionCategory = "planning"
    requiresApproval: bool = False


class Mission(MissionCreate):
    id: str
    status: MissionStatus
    createdAt: str
    updatedAt: str


class BossAgentAssessRequest(BaseModel):
    userCommand: str = Field(..., min_length=1)


class BossAgentAssessment(BaseModel):
    id: str
    command: str
    createdAt: str
    brutalAssessment: str
    objective: str
    recommendedMission: str
    assignedAgent: str
    priority: MissionPriority
    riskLevel: RiskLevel
    approvalRequired: bool
    requiredTools: List[str]
    blockers: List[str]
    nextAction: str
    reason: str
    suggestedMission: MissionCreate
    executionMode: Optional[ExecutionMode] = None
    selectedProvider: Optional[str] = None
    selectedModel: Optional[str] = None
    routeReason: Optional[str] = None


class ActivityLogEntry(BaseModel):
    id: str
    timestamp: str
    message: str
    tone: Literal["info", "success", "warning", "danger"] = "info"


class OutreachDraft(BaseModel):
    id: str
    leadId: str
    subject: str
    body: str
    status: Literal["draft", "awaiting_approval", "approved", "sent_placeholder"] = "awaiting_approval"
    approvalRequirement: ApprovalRequirement = "approval_required_before_contact"
    createdAt: str
    updatedAt: str


class BusinessLeadCreate(BaseModel):
    businessName: str
    category: Literal[
        "restaurant",
        "fitness",
        "home_services",
        "beauty",
        "medical",
        "professional_services",
        "retail",
        "other",
    ] = "other"
    city: str = "Unknown"
    state: str = "FL"
    locationLabel: str = ""
    location: str = ""
    websiteUrl: Optional[str] = None
    websiteStatus: WebsiteStatus = "unknown"
    socialUrls: List[str] = Field(default_factory=list)
    socialPresenceStatus: PresenceStrength = "unknown"
    googleBusinessStatus: PresenceStrength = "unknown"
    contactEmail: Optional[str] = None
    phone: Optional[str] = None
    source: Literal[
        "sample",
        "placeholder",
        "manual",
        "live_researched",
        "public_website",
        "public_social",
        "local_directory",
        "referral",
    ] = "manual"
    sourceType: LeadSourceType = "manual"
    weaknesses: List[str] = Field(default_factory=list)
    suggestedOffer: str = ""
    opportunityScore: int = Field(default=50, ge=1, le=100)
    confidenceScore: int = Field(default=45, ge=1, le=100)
    estimatedValue: EstimatedValue = "unknown"
    difficultyScore: int = Field(default=50, ge=1, le=100)
    riskLevel: RiskLevel = "low"
    digitalPresenceSummary: str = "Not audited yet."
    assignedAgent: str = "Local Business Scout"
    approvalRequirement: ApprovalRequirement = "approval_required_before_contact"


class BusinessLead(BusinessLeadCreate):
    id: str
    status: LeadStatus = "discovered"
    outreachDraft: Optional[OutreachDraft] = None
    createdAt: str
    updatedAt: str


class BusinessLeadPatch(BaseModel):
    businessName: Optional[str] = None
    category: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    locationLabel: Optional[str] = None
    websiteUrl: Optional[str] = None
    websiteStatus: Optional[WebsiteStatus] = None
    socialPresenceStatus: Optional[PresenceStrength] = None
    googleBusinessStatus: Optional[PresenceStrength] = None
    contactEmail: Optional[str] = None
    phone: Optional[str] = None
    sourceType: Optional[LeadSourceType] = None
    digitalPresenceSummary: Optional[str] = None
    weaknesses: Optional[List[str]] = None
    suggestedOffer: Optional[str] = None
    opportunityScore: Optional[int] = Field(default=None, ge=1, le=100)
    confidenceScore: Optional[int] = Field(default=None, ge=1, le=100)
    estimatedValue: Optional[EstimatedValue] = None
    difficultyScore: Optional[int] = Field(default=None, ge=1, le=100)
    riskLevel: Optional[RiskLevel] = None
    status: Optional[LeadStatus] = None
    assignedAgent: Optional[str] = None


class WorkflowRun(BaseModel):
    id: str
    workflowName: str
    status: Literal["queued", "running", "completed", "failed"] = "completed"
    createdAt: str
    updatedAt: str
    logs: List[ActivityLogEntry]
    createdLeadIds: List[str]


class AgentWorkspace(BaseModel):
    id: str
    agentName: str
    division: str
    role: str
    status: AgentWorkspaceStatus = "idle"
    currentMissionPlanId: Optional[str] = None
    currentMissionStepId: Optional[str] = None
    currentTaskSummary: Optional[str] = None
    lastActivityAt: str
    totalTasksCompleted: int = 0
    totalTasksFailed: int = 0
    totalApprovalsRequested: int = 0
    totalLearningNotesCreated: int = 0
    xp: int = 0
    level: int = 1
    reliabilityScore: int = Field(default=80, ge=0, le=100)
    usefulnessScore: int = Field(default=75, ge=0, le=100)
    notes: str = ""


class AgentWorkspaceEvent(BaseModel):
    id: str
    workspaceId: str
    agentName: str
    division: str
    eventType: AgentWorkspaceEventType
    title: str
    description: str
    relatedMissionPlanId: Optional[str] = None
    relatedMissionStepId: Optional[str] = None
    relatedToolExecutionId: Optional[str] = None
    relatedApprovalGateId: Optional[str] = None
    createdAt: str


class AgentArtifact(BaseModel):
    id: str
    agentName: str
    division: str
    artifactType: AgentArtifactType
    title: str
    content: str
    sourceType: ArtifactSourceType = "model_generated"
    status: ArtifactStatus = "draft"
    relatedLeadId: Optional[str] = None
    relatedMissionPlanId: Optional[str] = None
    relatedMissionStepId: Optional[str] = None
    createdAt: str
    updatedAt: str


class AgentArtifactPatch(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    sourceType: Optional[ArtifactSourceType] = None
    status: Optional[ArtifactStatus] = None


class WorkflowTemplateStep(BaseModel):
    id: str
    templateId: str
    stepNumber: int
    title: str
    assignedAgent: str
    stepType: WorkflowStepType
    requiredTools: List[str] = Field(default_factory=list)
    outputArtifactType: Optional[AgentArtifactType] = None
    approvalRequired: bool = False
    safeToAutoRun: bool = True
    successCriteria: List[str] = Field(default_factory=list)
    failureHandling: str = "Record blocker, keep external actions stopped, and ask Alfonzo for review."


class WorkflowTemplate(BaseModel):
    id: str
    name: str
    division: str
    description: str
    enabled: bool = True
    defaultPriority: MissionPriority = "high"
    riskLevel: RiskLevel = "medium"
    requiredAgents: List[str] = Field(default_factory=list)
    requiredTools: List[str] = Field(default_factory=list)
    steps: List[WorkflowTemplateStep] = Field(default_factory=list)
    approvalRules: List[str] = Field(default_factory=list)
    successCriteria: List[str] = Field(default_factory=list)
    createdAt: str
    updatedAt: str


class WorkflowStartRequest(BaseModel):
    goal: str = "Find a local business opportunity and prepare service assets."
    city: FloridaCity | Literal["all"] = "Jacksonville"
    category: Optional[str] = None
    maxLeads: int = Field(default=1, ge=1, le=10)
    mode: Literal["placeholder", "manual", "imported", "live_researched"] = "placeholder"


class EndToEndWorkflowRun(BaseModel):
    id: str
    templateId: str
    name: str
    division: str
    status: WorkflowRunStatus = "planned"
    startedAt: str
    completedAt: Optional[str] = None
    artifactsCreated: List[str] = Field(default_factory=list)
    approvalsCreated: List[str] = Field(default_factory=list)
    summary: str = ""
    learningSummary: str = ""
    stepResults: List[Dict[str, Any]] = Field(default_factory=list)


class ResearchSource(BaseModel):
    id: str
    name: str
    kind: ResearchSourceKind
    url: Optional[str] = None
    enabled: bool = True


class TrendItem(BaseModel):
    id: str
    title: str
    summary: str
    sourceName: str
    sourceUrl: Optional[str] = None
    publishedAt: Optional[str] = None
    fetchedAt: str
    rawCategory: str = "business"


class MarketOpportunity(BaseModel):
    id: str
    trendItemId: str
    category: OpportunityCategory
    score: int = Field(ge=1, le=100)
    whyItMatters: str
    recommendedBusinessTypes: List[str]
    suggestedMissionTitle: str
    suggestedMissionDescription: str
    practicality: int = Field(ge=1, le=100)
    likelyProfit: int = Field(ge=1, le=100)
    executionDifficulty: int = Field(ge=1, le=100)
    risk: RiskLevel
    createdAt: str


class ResearchRun(BaseModel):
    id: str
    agentId: str
    query: str
    status: ResearchRunStatus
    sources: List[ResearchSource]
    trendItemIds: List[str]
    opportunityIds: List[str]
    logs: List[ActivityLogEntry]
    createdAt: str
    updatedAt: str


class LeadResearchTaskCreate(BaseModel):
    niche: str
    location: str
    sourceMode: Literal["placeholder", "manual", "live_researched"] = "placeholder"


class LeadResearchTask(LeadResearchTaskCreate):
    id: str
    status: Literal["queued", "completed", "failed"] = "completed"
    assignedAgent: str = "Local Business Scout"
    createdLeadIds: List[str]
    logs: List[ActivityLogEntry]
    createdAt: str
    updatedAt: str


class WebsiteAuditCreate(BaseModel):
    leadId: Optional[str] = None
    businessName: Optional[str] = None
    websiteUrl: str
    city: Optional[str] = None


class WebsiteAudit(WebsiteAuditCreate):
    id: str
    status: AuditStatus
    findings: List[str]
    overallScore: int = Field(ge=1, le=100)
    opportunityScore: int = Field(ge=1, le=100)
    confidenceScore: int = Field(ge=1, le=100)
    suggestedServicePackage: str
    recommendedOutreachAngle: str
    createdAt: str
    updatedAt: str


class NoWebsiteOpportunity(BaseModel):
    id: str
    leadId: str
    businessName: str
    city: str
    category: str
    opportunityScore: int = Field(ge=1, le=100)
    confidenceScore: int = Field(ge=1, le=100)
    suggestedStarterOffer: str
    recommendedOutreachAngle: str
    reasoning: str
    createdAt: str
    updatedAt: str


class DigitalPresenceAudit(BaseModel):
    id: str
    leadId: str
    hasWebsite: Literal["yes", "no", "unknown"]
    websiteStatus: WebsiteStatus
    websiteQuality: QualityStatus
    socialPresenceStatus: PresenceStrength
    googleBusinessStatus: PresenceStrength
    contactFunnelStatus: QualityStatus
    bookingLeadCaptureStatus: Literal["present", "missing", "unknown"]
    brandConsistencyStatus: PresenceStrength
    confidenceScore: int = Field(ge=1, le=100)
    findings: List[str]
    recommendedNextAgent: str
    createdAt: str
    updatedAt: str


class LocalMarketProfile(BaseModel):
    id: str
    city: str
    niches: List[str]
    currentTrends: List[str]
    promisingCategories: List[str]
    avoidedCategories: List[str]
    notes: str
    updatedAt: str


class LearningMemoryCreate(BaseModel):
    memoryType: str
    title: str
    content: str
    relatedCity: Optional[str] = None
    relatedCategory: Optional[str] = None
    relatedAgent: Optional[str] = None
    confidence: int = Field(default=60, ge=1, le=100)
    impactScore: int = Field(default=50, ge=1, le=100)


class LearningMemory(LearningMemoryCreate):
    id: str
    createdAt: str
    updatedAt: str


class AgentPerformanceRecord(BaseModel):
    id: str
    agentName: str
    workflowName: str
    taskSummary: str
    result: str
    userDecision: Optional[str] = None
    lessonLearned: str
    createdAt: str


class LeadOutcomeCreate(BaseModel):
    status: LeadStatus = "archived"
    outcomeType: OutcomeType
    notes: str = ""


class LeadOutcome(LeadOutcomeCreate):
    id: str
    leadId: str
    createdAt: str


class FloridaBusinessScanRequest(BaseModel):
    city: Literal["Jacksonville", "Tallahassee", "Orlando", "Tampa", "all"] = "all"
    category: Optional[str] = None
    opportunityType: Optional[str] = None
    maxLeads: int = Field(default=8, ge=1, le=40)
    mode: LeadSourceType = "placeholder"


class OrchestratorPlanRequest(BaseModel):
    goal: str = Field(..., min_length=1)


class MissionPlan(BaseModel):
    id: str
    title: str
    originalGoal: str
    createdBy: str = "Alfonzo"
    status: MissionPlanStatus = "planned"
    priority: MissionPriority = "high"
    riskLevel: RiskLevel = "medium"
    approvalRequired: bool = False
    createdAt: str
    updatedAt: str


class MissionStep(BaseModel):
    id: str
    missionPlanId: str
    stepNumber: int
    title: str
    description: str
    division: str = "Command"
    assignedAgent: str
    status: MissionStepStatus = "queued"
    dependsOnStepIds: List[str] = Field(default_factory=list)
    riskLevel: RiskLevel = "low"
    approvalRequired: bool = False
    input: Dict[str, Any] = Field(default_factory=dict)
    output: Dict[str, Any] = Field(default_factory=dict)
    selectedProvider: Optional[str] = None
    selectedModel: Optional[str] = None
    executionMode: Optional[ExecutionMode] = None
    fallbackUsed: Optional[bool] = None
    fallbackReason: Optional[str] = None
    executionResultId: Optional[str] = None
    routeReason: Optional[str] = None
    settingInfluence: Optional[str] = None
    durationMs: Optional[int] = None
    timeoutSeconds: Optional[int] = None
    error: Optional[str] = None
    requiredTools: List[str] = Field(default_factory=list)
    toolAccessStatus: str = "not_checked"
    toolExecutionIds: List[str] = Field(default_factory=list)
    blockedReason: Optional[str] = None
    approvalGateId: Optional[str] = None
    createdAt: str
    updatedAt: str


class MissionPlanDetail(MissionPlan):
    steps: List[MissionStep]


class ApprovalGate(BaseModel):
    id: str
    missionPlanId: str
    missionStepId: Optional[str] = None
    approvalType: str
    reason: str
    requestedAction: str
    requestingAgent: str = "Alfonzo - Boss Agent"
    division: str = "Command"
    riskLevel: RiskLevel = "high"
    externalFacing: bool = True
    paidAction: bool = False
    destructive: bool = False
    summary: str = ""
    payloadPreview: str = ""
    expectedResult: str = ""
    rollbackNote: str = "No action executes until approval. If a future live tool executes, rollback depends on that provider."
    status: ApprovalGateStatus = "pending"
    createdAt: str
    decidedAt: Optional[str] = None


class AgentTask(BaseModel):
    id: str
    missionPlanId: str
    missionStepId: str
    agentName: str
    taskType: str
    input: Dict[str, Any] = Field(default_factory=dict)
    output: Dict[str, Any] = Field(default_factory=dict)
    selectedProvider: Optional[str] = None
    selectedModel: Optional[str] = None
    executionMode: Optional[ExecutionMode] = None
    executionResultId: Optional[str] = None
    status: AgentTaskStatus = "queued"
    createdAt: str
    updatedAt: str


class OrchestratorRun(BaseModel):
    id: str
    missionPlanId: str
    status: MissionPlanStatus
    startedAt: str
    completedAt: Optional[str] = None
    summary: str = ""
    logs: List[ActivityLogEntry] = Field(default_factory=list)


class CommandCenterRequest(BaseModel):
    command: str = Field(..., min_length=1)


class CommandClassification(BaseModel):
    detectedDivision: str
    detectedIntent: str
    recommendedWorkflow: str
    requiredAgents: List[str]
    requiredTools: List[str]
    riskLevel: RiskLevel
    approvalRequired: bool
    canRunNow: bool
    blockers: List[str]
    nextAction: str


class CommandCenterResponse(BaseModel):
    id: str
    command: str
    createdAt: str
    assessment: BossAgentAssessment
    classification: CommandClassification
    missionPlan: Optional[MissionPlanDetail] = None
    timeline: List[str]
    toolWarnings: List[str]
    recommendedNextActions: List[str]


class AgentRuntimeProfileCreate(BaseModel):
    agentName: str
    division: str
    role: str
    preferredModelProvider: str
    preferredModel: str
    fallbackModelProvider: str
    fallbackModel: str
    taskTypes: List[str] = Field(default_factory=list)
    autonomyLevel: AutonomyLevel = "assisted"
    maxRiskAllowedWithoutApproval: RiskLevel = "low"
    toolPermissions: List[str] = Field(default_factory=list)
    memoryAccessLevel: Literal["none", "read", "write", "read_write"] = "read"
    costSensitivity: CostSensitivity = "medium"
    enabled: bool = True


class AgentRuntimeProfile(AgentRuntimeProfileCreate):
    id: str
    createdAt: str
    updatedAt: str


class AgentRuntimeProfilePatch(BaseModel):
    preferredModelProvider: Optional[str] = None
    preferredModel: Optional[str] = None
    fallbackModelProvider: Optional[str] = None
    fallbackModel: Optional[str] = None
    autonomyLevel: Optional[AutonomyLevel] = None
    maxRiskAllowedWithoutApproval: Optional[RiskLevel] = None
    toolPermissions: Optional[List[str]] = None
    memoryAccessLevel: Optional[Literal["none", "read", "write", "read_write"]] = None
    costSensitivity: Optional[CostSensitivity] = None
    enabled: Optional[bool] = None


class ModelProvider(BaseModel):
    id: str
    name: str
    type: ModelProviderType
    status: ProviderStatus = "not_configured"
    supportsStreaming: bool = False
    supportsToolUse: bool = False
    supportsVision: bool = False
    supportsCodeExecution: bool = False
    notes: str = ""


class ModelProviderPatch(BaseModel):
    status: Optional[ProviderStatus] = None
    notes: Optional[str] = None


class OpenAIProviderSettings(BaseModel):
    id: str = "default"
    enabled: bool = False
    defaultModel: str = "gpt-5.1"
    alfonzoModel: str = "gpt-5.1"
    criticModel: str = "gpt-5.1"
    allowCloudForAlfonzo: bool = False
    allowCloudForCritic: bool = False
    allowCloudForSubAgents: bool = False
    monthlyBudgetLimit: Optional[float] = None
    perRunBudgetLimit: Optional[float] = None
    updatedAt: str


class OpenAIProviderSettingsPatch(BaseModel):
    enabled: Optional[bool] = None
    defaultModel: Optional[str] = None
    alfonzoModel: Optional[str] = None
    criticModel: Optional[str] = None
    allowCloudForAlfonzo: Optional[bool] = None
    allowCloudForCritic: Optional[bool] = None
    allowCloudForSubAgents: Optional[bool] = None
    monthlyBudgetLimit: Optional[float] = None
    perRunBudgetLimit: Optional[float] = None


class OpenAIProviderStatus(BaseModel):
    status: ProviderStatus
    enabled: bool
    configured: bool
    apiKeyPresent: bool
    defaultModel: str
    alfonzoModel: str
    criticModel: str
    detail: str
    lastTestedAt: Optional[str] = None
    lastDurationMs: Optional[int] = None
    lastModel: Optional[str] = None
    inputTokenEstimate: Optional[int] = None
    outputTokenEstimate: Optional[int] = None
    estimatedCostUsd: Optional[float] = None
    errorCategory: Optional[str] = None


ModelRoleName = Literal[
    "alfonzo_executive",
    "critic_risk",
    "research",
    "drafting",
    "classification",
    "summarization",
    "ecommerce_ideation",
    "mail_drafting",
    "code_review_planning",
    "fallback",
]


class ModelRoleConfig(BaseModel):
    id: str
    roleName: ModelRoleName
    primaryProvider: str
    primaryModel: str
    secondaryProvider: str = "ollama-local"
    secondaryModel: str = "llama3.1:8b"
    fallbackProvider: str = "deterministic-local"
    fallbackModel: str = "local-fallback-rules"
    maxInputCharacters: int = Field(default=6000, ge=500, le=50000)
    maxOutputCharacters: int = Field(default=4000, ge=500, le=50000)
    temperature: float = Field(default=0.2, ge=0, le=2)
    reasoningLevel: Optional[str] = None
    enabled: bool = True
    notes: str = ""
    updatedAt: str


class ModelRoleConfigPatch(BaseModel):
    primaryProvider: Optional[str] = None
    primaryModel: Optional[str] = None
    secondaryProvider: Optional[str] = None
    secondaryModel: Optional[str] = None
    fallbackProvider: Optional[str] = None
    fallbackModel: Optional[str] = None
    maxInputCharacters: Optional[int] = Field(default=None, ge=500, le=50000)
    maxOutputCharacters: Optional[int] = Field(default=None, ge=500, le=50000)
    temperature: Optional[float] = Field(default=None, ge=0, le=2)
    reasoningLevel: Optional[str] = None
    enabled: Optional[bool] = None
    notes: Optional[str] = None


class CostGovernanceSettings(BaseModel):
    id: str = "default"
    enabled: bool = True
    monthlyBudgetUsd: float = 20.0
    dailyBudgetUsd: float = 1.0
    perRunBudgetUsd: float = 0.05
    perCycleBudgetUsd: float = 0.15
    warnAtPercent: int = Field(default=50, ge=1, le=100)
    pauseAtPercent: int = Field(default=90, ge=1, le=100)
    allowOverrideWithApproval: bool = True
    hardStopWhenExceeded: bool = True
    resetDayOfMonth: int = Field(default=1, ge=1, le=28)
    updatedAt: str


class CostGovernanceSettingsPatch(BaseModel):
    enabled: Optional[bool] = None
    monthlyBudgetUsd: Optional[float] = Field(default=None, ge=0)
    dailyBudgetUsd: Optional[float] = Field(default=None, ge=0)
    perRunBudgetUsd: Optional[float] = Field(default=None, ge=0)
    perCycleBudgetUsd: Optional[float] = Field(default=None, ge=0)
    warnAtPercent: Optional[int] = Field(default=None, ge=1, le=100)
    pauseAtPercent: Optional[int] = Field(default=None, ge=1, le=100)
    allowOverrideWithApproval: Optional[bool] = None
    hardStopWhenExceeded: Optional[bool] = None
    resetDayOfMonth: Optional[int] = Field(default=None, ge=1, le=28)


class UsageLedgerEntry(BaseModel):
    id: str
    provider: str
    model: str
    agentName: str
    division: str
    taskType: str
    missionPlanId: Optional[str] = None
    missionStepId: Optional[str] = None
    runCycleId: Optional[str] = None
    inputTokenEstimate: int = 0
    outputTokenEstimate: int = 0
    totalTokenEstimate: int = 0
    estimatedCostUsd: Optional[float] = None
    actualCostUsd: Optional[float] = None
    durationMs: Optional[int] = None
    status: str
    createdAt: str


class CostDecision(BaseModel):
    id: str
    requestedProvider: str
    requestedModel: str
    agentName: str
    taskType: str
    estimatedCostUsd: Optional[float] = None
    budgetRemainingDaily: Optional[float] = None
    budgetRemainingMonthly: Optional[float] = None
    decision: Literal["allowed", "allowed_with_warning", "blocked_budget_exceeded", "approval_required"]
    reason: str
    createdAt: str


class CostCheckRequest(BaseModel):
    provider: str
    model: str
    agentName: str = "Alfonzo - Boss Agent"
    taskType: str = "cost_check"
    inputCharacters: int = 1000
    outputCharacters: int = 500


class CostSummary(BaseModel):
    dailyEstimatedUsd: float = 0.0
    monthlyEstimatedUsd: float = 0.0
    dailyBudgetUsd: float = 0.0
    monthlyBudgetUsd: float = 0.0
    dailyRemainingUsd: float = 0.0
    monthlyRemainingUsd: float = 0.0
    recentUsageCount: int = 0
    recentDecisions: List[CostDecision] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class ModelPricingConfig(BaseModel):
    id: str
    provider: str
    model: str
    inputPricePerMillionTokens: Optional[float] = None
    outputPricePerMillionTokens: Optional[float] = None
    notes: str = ""
    updatedAt: str


class ModelPricingConfigPatch(BaseModel):
    inputPricePerMillionTokens: Optional[float] = Field(default=None, ge=0)
    outputPricePerMillionTokens: Optional[float] = Field(default=None, ge=0)
    notes: Optional[str] = None


class RealDataSettings(BaseModel):
    id: str = "default"
    mode: Literal["placeholder_allowed", "real_preferred", "real_only_when_configured", "no_placeholder"] = "real_preferred"
    allowSampleData: bool = True
    allowPlaceholderLeads: bool = True
    allowPlaceholderEcommerceIdeas: bool = True
    allowSampleMail: bool = True
    requireSourceLabels: bool = True
    updatedAt: str


class RealDataSettingsPatch(BaseModel):
    mode: Optional[Literal["placeholder_allowed", "real_preferred", "real_only_when_configured", "no_placeholder"]] = None
    allowSampleData: Optional[bool] = None
    allowPlaceholderLeads: Optional[bool] = None
    allowPlaceholderEcommerceIdeas: Optional[bool] = None
    allowSampleMail: Optional[bool] = None
    requireSourceLabels: Optional[bool] = None


LiveOperationsMode = Literal["development", "guided_live", "live_safe", "live_pilot", "paused"]
LiveLogView = Literal["recent_work", "approvals", "agent_activity", "system_health"]


class LiveOperationsSettings(BaseModel):
    id: str = "default"
    mode: LiveOperationsMode = "live_pilot"
    requireOpenAIForAlfonzo: bool = False
    allowEmergencyFallback: bool = True
    allowPlaceholderData: bool = True
    requireApprovalForExternalActions: bool = True
    requireApprovalForPaidActions: bool = True
    requireApprovalForDestructiveActions: bool = True
    defaultLogView: LiveLogView = "recent_work"
    maxCloudCallsPerRun: int = Field(default=3, ge=0, le=100)
    maxCloudCallsPerCycle: int = Field(default=5, ge=0, le=500)
    requireCostPreviewBeforeRun: bool = True
    preferCompactPrompts: bool = True
    enablePromptCompression: bool = True
    enableCloudForSubAgents: bool = False
    cloudSubAgentAllowlist: List[str] = Field(default_factory=lambda: ["Critic / Risk Agent"])
    updatedAt: str


class LiveOperationsSettingsPatch(BaseModel):
    mode: Optional[LiveOperationsMode] = None
    requireOpenAIForAlfonzo: Optional[bool] = None
    allowEmergencyFallback: Optional[bool] = None
    allowPlaceholderData: Optional[bool] = None
    requireApprovalForExternalActions: Optional[bool] = None
    requireApprovalForPaidActions: Optional[bool] = None
    requireApprovalForDestructiveActions: Optional[bool] = None
    defaultLogView: Optional[LiveLogView] = None
    maxCloudCallsPerRun: Optional[int] = Field(default=None, ge=0, le=100)
    maxCloudCallsPerCycle: Optional[int] = Field(default=None, ge=0, le=500)
    requireCostPreviewBeforeRun: Optional[bool] = None
    preferCompactPrompts: Optional[bool] = None
    enablePromptCompression: Optional[bool] = None
    enableCloudForSubAgents: Optional[bool] = None
    cloudSubAgentAllowlist: Optional[List[str]] = None


class LiveOperationsStatus(BaseModel):
    alfonzoLiveStatus: str
    selectedAlfonzoProvider: str
    selectedAlfonzoModel: str
    openaiConfigured: bool
    openaiEnabled: bool
    costGovernanceReady: bool
    budgetRemaining: Optional[float] = None
    realDataMode: str
    placeholderAllowed: bool
    pendingApprovalCount: int
    connectedToolCount: int
    blockedToolCount: int
    readyForLiveSafeRun: bool
    blockers: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    recommendedNextActions: List[str] = Field(default_factory=list)


class LiveRunCostPreviewRequest(BaseModel):
    selectedRoutines: List[str] = Field(default_factory=list)
    command: Optional[str] = None
    goal: Optional[str] = None
    mode: Optional[LiveOperationsMode] = None


class LiveRunCostPreview(BaseModel):
    projectedCloudCalls: int
    projectedLocalFallbackCalls: int
    estimatedInputTokens: int
    estimatedOutputTokens: int
    estimatedCostMinUsd: Optional[float] = None
    estimatedCostMaxUsd: Optional[float] = None
    budgetRemainingDaily: Optional[float] = None
    budgetRemainingMonthly: Optional[float] = None
    willRun: bool
    blockers: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    recommendation: str
    modelsExpected: List[str] = Field(default_factory=list)


class LiveAlfonzoTestResult(BaseModel):
    status: str
    message: str
    execution: Optional[Dict[str, Any]] = None
    providerStatus: Optional[OpenAIProviderStatus] = None
    estimatedCostUsd: Optional[float] = None
    recommendedAction: str


class SourceReadinessItem(BaseModel):
    division: str
    liveReadinessScore: int = Field(ge=0, le=100)
    realDataStatus: str
    connectedTools: List[str] = Field(default_factory=list)
    missingTools: List[str] = Field(default_factory=list)
    placeholderAllowed: bool
    placeholderRecordsCount: int = 0
    realRecordsCount: int = 0
    nextConnectorNeeded: str
    currentBlockers: List[str] = Field(default_factory=list)
    approvalRules: List[str] = Field(default_factory=list)


class OperationsActivitySummary(BaseModel):
    generatedAt: str
    completedCycles: int
    recentAgentExecutions: int
    recentToolExecutions: int
    pendingApprovals: int
    failedExecutions: int
    estimatedCostToday: float = 0.0
    placeholderRecords: int = 0
    realRecords: int = 0
    highlights: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class OpenAIKeychainStatus(BaseModel):
    supported: bool
    stored: bool
    source: Literal["environment", "keychain", "none"]
    detail: str


class OpenAIKeychainStoreRequest(BaseModel):
    apiKey: str = Field(min_length=20, max_length=4096)


class ToolDefinition(BaseModel):
    id: str
    name: str
    description: str
    category: str
    status: ToolStatus = "not_configured"
    riskLevel: RiskLevel = "low"
    autonomyLevel: ToolAutonomyLevel = "manual_only"
    allowedAgents: List[str] = Field(default_factory=list)
    allowedDivisions: List[str] = Field(default_factory=list)
    requiredCapabilities: List[str] = Field(default_factory=list)
    requiresApprovalForUse: bool = False
    requiresApprovalForExternalAction: bool = True
    readOnly: bool = True
    draftOnly: bool = False
    writeEnabled: bool = False
    destructive: bool = False
    externalFacing: bool = False
    paidAction: bool = False
    credentialRequired: bool = False
    configured: bool = False
    lastHealthCheckAt: Optional[str] = None
    notes: str = ""
    createdAt: str
    updatedAt: str


class ToolDefinitionPatch(BaseModel):
    status: Optional[ToolStatus] = None
    autonomyLevel: Optional[ToolAutonomyLevel] = None
    requiresApprovalForUse: Optional[bool] = None
    requiresApprovalForExternalAction: Optional[bool] = None
    configured: Optional[bool] = None
    notes: Optional[str] = None


class ToolPermission(BaseModel):
    id: str
    toolId: str
    agentName: str
    division: str
    canUse: bool = True
    canRead: bool = True
    canDraft: bool = False
    canWrite: bool = False
    canExecute: bool = False
    requiresApproval: bool = False
    maxRiskAllowedWithoutApproval: RiskLevel = "low"
    createdAt: str
    updatedAt: str


class ToolPermissionPatch(BaseModel):
    canUse: Optional[bool] = None
    canRead: Optional[bool] = None
    canDraft: Optional[bool] = None
    canWrite: Optional[bool] = None
    canExecute: Optional[bool] = None
    requiresApproval: Optional[bool] = None
    maxRiskAllowedWithoutApproval: Optional[RiskLevel] = None


class ToolExecutionRecord(BaseModel):
    id: str
    toolId: str
    toolName: str
    agentName: str
    division: str
    missionPlanId: Optional[str] = None
    missionStepId: Optional[str] = None
    actionType: str
    inputPreview: str = ""
    outputPreview: str = ""
    status: ToolExecutionStatus
    riskLevel: RiskLevel
    approvalRequired: bool
    approvalGateId: Optional[str] = None
    error: Optional[str] = None
    startedAt: str
    completedAt: Optional[str] = None
    durationMs: Optional[int] = None


class ToolAccessDecision(BaseModel):
    id: str
    toolId: str
    toolName: str
    agentName: str
    requestedAction: str
    decision: ToolAccessDecisionValue
    reason: str
    riskLevel: RiskLevel
    createdAt: str


class ToolAccessCheckRequest(BaseModel):
    toolId: str
    agentName: str
    division: str
    requestedAction: str = "read"
    missionPlanId: Optional[str] = None
    missionStepId: Optional[str] = None
    riskLevel: RiskLevel = "low"


class ToolExecutionRequest(ToolAccessCheckRequest):
    inputPreview: str = ""


class SlackProviderStatus(BaseModel):
    id: str = "default"
    status: SlackProviderState = "not_configured"
    workspaceName: Optional[str] = None
    botUserId: Optional[str] = None
    botTokenDetected: bool = False
    appTokenDetected: bool = False
    signingSecretDetected: bool = False
    socketModeEnabled: bool = False
    socketModeConnected: bool = False
    lastCheckedAt: str
    error: Optional[str] = None
    setupChecklist: Dict[str, bool] = Field(default_factory=dict)


class SlackChannelMapping(BaseModel):
    id: str
    channelPurpose: SlackChannelPurpose
    slackChannelId: str
    slackChannelName: str
    enabled: bool = True
    postAgentUpdates: bool = False
    postApprovals: bool = False
    postErrors: bool = True
    postWorkflowSummaries: bool = True
    minimumImportance: SlackEventImportance = "important"
    ingestCommands: bool = False
    createdAt: str
    updatedAt: str


class SlackChannelMappingCreate(BaseModel):
    channelPurpose: SlackChannelPurpose
    slackChannelId: str
    slackChannelName: str
    enabled: bool = True
    postAgentUpdates: bool = False
    postApprovals: bool = False
    postErrors: bool = True
    postWorkflowSummaries: bool = True
    minimumImportance: SlackEventImportance = "important"
    ingestCommands: bool = False


class SlackChannelMappingPatch(BaseModel):
    slackChannelId: Optional[str] = None
    slackChannelName: Optional[str] = None
    enabled: Optional[bool] = None
    postAgentUpdates: Optional[bool] = None
    postApprovals: Optional[bool] = None
    postErrors: Optional[bool] = None
    postWorkflowSummaries: Optional[bool] = None
    minimumImportance: Optional[SlackEventImportance] = None
    ingestCommands: Optional[bool] = None


class SlackMessageRecord(BaseModel):
    id: str
    slackChannelId: str
    slackChannelName: str
    slackMessageTs: Optional[str] = None
    internalMessageId: Optional[str] = None
    relatedAgentName: Optional[str] = None
    relatedWorkflowRunId: Optional[str] = None
    relatedApprovalGateId: Optional[str] = None
    messageType: str
    importance: SlackEventImportance = "normal"
    direction: SlackMessageDirection
    status: SlackMessageStatus
    preview: str
    createdAt: str


class SlackCommandRecord(BaseModel):
    id: str
    channelId: str
    userId: str
    text: str
    commandType: SlackCommandType = "unknown"
    status: SlackCommandStatus = "received"
    relatedWorkflowRunId: Optional[str] = None
    relatedApprovalGateId: Optional[str] = None
    responseSummary: Optional[str] = None
    createdAt: str


class SlackPostTestMessageRequest(BaseModel):
    channelId: Optional[str] = None
    text: str = "Mission Control Slack integration test. No external action was executed."


class SlackSyncAgentEventRequest(BaseModel):
    eventId: str
    channelPurpose: SlackChannelPurpose = "agent_activity"


class SlackSyncApprovalRequest(BaseModel):
    approvalGateId: str
    channelPurpose: SlackChannelPurpose = "approvals"


class SlackSocketStatus(BaseModel):
    enabled: bool
    configured: bool
    connected: bool
    status: str
    detail: str


class KanbanBoard(BaseModel):
    id: str
    name: str
    division: str = "Command"
    source: KanbanSource = "internal"
    slackChannelId: Optional[str] = None
    enabled: bool = True
    createdAt: str
    updatedAt: str


class KanbanBoardCreate(BaseModel):
    name: str
    division: str = "Command"
    source: KanbanSource = "internal"
    slackChannelId: Optional[str] = None
    enabled: bool = True


class KanbanCard(BaseModel):
    id: str
    boardId: str
    title: str
    description: str = ""
    status: KanbanCardStatus = "todo"
    assignedAgent: Optional[str] = None
    priority: MissionPriority = "medium"
    relatedWorkflowRunId: Optional[str] = None
    relatedArtifactId: Optional[str] = None
    relatedApprovalGateId: Optional[str] = None
    slackThreadTs: Optional[str] = None
    lastSyncedToSlackAt: Optional[str] = None
    createdAt: str
    updatedAt: str


class KanbanCardCreate(BaseModel):
    title: str
    description: str = ""
    status: KanbanCardStatus = "todo"
    assignedAgent: Optional[str] = None
    priority: MissionPriority = "medium"
    relatedWorkflowRunId: Optional[str] = None
    relatedArtifactId: Optional[str] = None
    relatedApprovalGateId: Optional[str] = None


class KanbanCardPatch(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[KanbanCardStatus] = None
    assignedAgent: Optional[str] = None
    priority: Optional[MissionPriority] = None
    relatedWorkflowRunId: Optional[str] = None
    relatedArtifactId: Optional[str] = None
    relatedApprovalGateId: Optional[str] = None
    slackThreadTs: Optional[str] = None
    lastSyncedToSlackAt: Optional[str] = None


class OperationsLiveSummary(BaseModel):
    generatedAt: str
    currentRunState: Dict[str, Any] = Field(default_factory=dict)
    activeWorkflows: List[Dict[str, Any]] = Field(default_factory=list)
    activeAgents: List[Dict[str, Any]] = Field(default_factory=list)
    recentArtifacts: List[Dict[str, Any]] = Field(default_factory=list)
    pendingApprovals: List[Dict[str, Any]] = Field(default_factory=list)
    kanbanStatus: Dict[str, Any] = Field(default_factory=dict)
    slackSyncStatus: Dict[str, Any] = Field(default_factory=dict)
    gmailStatus: Dict[str, Any] = Field(default_factory=dict)
    openAIStatus: Dict[str, Any] = Field(default_factory=dict)
    budgetStatus: Dict[str, Any] = Field(default_factory=dict)
    toolReadinessHighlights: Dict[str, Any] = Field(default_factory=dict)
    errors: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    recommendedOperatorActions: List[str] = Field(default_factory=list)


class ProductionReadinessStatus(BaseModel):
    generatedAt: str
    backendHealthy: bool
    databaseHealthy: bool
    migrationsCurrent: bool
    openAIConfigured: bool
    costGovernanceConfigured: bool
    gmailConfigured: bool
    slackConfigured: bool
    approvalConsoleReady: bool
    liveOperationsMode: str
    secretsSafe: bool
    localRuntimePathsIgnored: bool
    unresolvedCriticalWarnings: List[str] = Field(default_factory=list)
    deploymentBlockers: List[str] = Field(default_factory=list)
    recommendedNextSteps: List[str] = Field(default_factory=list)


class AutonomousRunState(BaseModel):
    id: str = "default"
    status: AutonomousRunStatus = "idle"
    mode: AutonomousRunMode = "safe_autonomous"
    startedAt: Optional[str] = None
    stoppedAt: Optional[str] = None
    lastCycleAt: Optional[str] = None
    nextCycleAt: Optional[str] = None
    activeCycleId: Optional[str] = None
    summary: str = "Autonomous run mode is idle."
    error: Optional[str] = None


class AutonomousRunCycle(BaseModel):
    id: str
    cycleNumber: int
    status: AutonomousCycleStatus = "planned"
    startedAt: str
    completedAt: Optional[str] = None
    triggerType: AutonomousTriggerType = "manual_run"
    selectedDivisions: List[str] = Field(default_factory=list)
    missionsCreated: List[str] = Field(default_factory=list)
    stepsRun: int = 0
    approvalsCreated: List[str] = Field(default_factory=list)
    findingsSummary: str = ""
    nextRecommendedActions: List[str] = Field(default_factory=list)
    learningSummary: str = ""
    systemImprovementSummary: str = ""
    error: Optional[str] = None


class AutonomousRoutine(BaseModel):
    id: str
    name: str
    description: str
    division: str
    enabled: bool = True
    priority: MissionPriority = "medium"
    cadence: AutonomousCadence = "each_run"
    safeToAutoRun: bool = True
    requiresApproval: bool = False
    requiredTools: List[str] = Field(default_factory=list)
    assignedAgents: List[str] = Field(default_factory=list)
    lastRunAt: Optional[str] = None
    nextRunAt: Optional[str] = None


class AutonomousRoutinePatch(BaseModel):
    enabled: Optional[bool] = None
    priority: Optional[MissionPriority] = None
    cadence: Optional[AutonomousCadence] = None


class MailDraftTask(BaseModel):
    id: str
    purpose: str
    recipient: Optional[str] = None
    subject: str
    body: str
    status: MailDraftStatus = "draft"
    approvalRequired: bool = True
    createdAt: str
    updatedAt: str


class AdminTask(BaseModel):
    id: str
    title: str
    description: str
    category: AdminTaskCategory | str = "other"
    priority: MissionPriority = "medium"
    status: AdminTaskStatus | str = "todo"
    source: str = "local"
    relatedMailDraftId: Optional[str] = None
    relatedMessageId: Optional[str] = None
    assignedAgent: str
    approvalRequired: bool = True
    dueAt: Optional[str] = None
    createdAt: str
    updatedAt: str


class MailProviderStatus(BaseModel):
    id: str = "default"
    provider: MailProviderKind = "gmail"
    status: MailProviderConnectionStatus = "not_configured"
    connectedEmail: Optional[str] = None
    scopes: List[str] = Field(default_factory=list)
    lastCheckedAt: str
    error: Optional[str] = None
    notes: str = "Gmail OAuth is not configured. Local/sample mail workflows remain available."


class MailMessageSummary(BaseModel):
    id: str
    provider: MailProviderKind = "gmail"
    providerMessageId: Optional[str] = None
    threadId: Optional[str] = None
    fromName: Optional[str] = None
    fromEmail: Optional[str] = None
    subject: str
    snippet: str
    receivedAt: Optional[str] = None
    labels: List[str] = Field(default_factory=list)
    importance: MailImportance = "unknown"
    category: MailCategory = "unknown"
    actionRequired: bool = False
    summary: str = ""
    sourceType: Literal["gmail", "manual", "sample", "imported"] = "manual"
    createdAt: str
    updatedAt: str


class MailMessageSummaryCreate(BaseModel):
    provider: MailProviderKind = "gmail"
    providerMessageId: Optional[str] = None
    threadId: Optional[str] = None
    fromName: Optional[str] = None
    fromEmail: Optional[str] = None
    subject: str
    snippet: str
    receivedAt: Optional[str] = None
    labels: List[str] = Field(default_factory=list)
    importance: MailImportance = "unknown"
    category: MailCategory = "unknown"
    actionRequired: bool = False
    summary: str = ""
    sourceType: Literal["gmail", "manual", "sample", "imported"] = "manual"


class MailDraftCreate(BaseModel):
    relatedMessageId: Optional[str] = None
    purpose: str = "reply"
    to: str
    cc: Optional[str] = None
    bcc: Optional[str] = None
    subject: str
    body: str
    tone: str = "professional"
    status: MailDraftStatusV2 = "local_draft"
    approvalRequired: bool = True
    createdByAgent: str = "Email Draft Agent"


class MailDraft(BaseModel):
    id: str
    providerDraftId: Optional[str] = None
    relatedMessageId: Optional[str] = None
    purpose: str
    to: str
    cc: Optional[str] = None
    bcc: Optional[str] = None
    subject: str
    body: str
    tone: str = "professional"
    status: MailDraftStatusV2 = "local_draft"
    approvalRequired: bool = True
    approvalGateId: Optional[str] = None
    createdByAgent: str = "Email Draft Agent"
    createdAt: str
    updatedAt: str


class MailDraftPatch(BaseModel):
    to: Optional[str] = None
    cc: Optional[str] = None
    bcc: Optional[str] = None
    providerDraftId: Optional[str] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    tone: Optional[str] = None
    status: Optional[MailDraftStatusV2] = None
    approvalGateId: Optional[str] = None


class GmailAuthUrlResponse(BaseModel):
    status: MailProviderConnectionStatus
    authUrl: Optional[str] = None
    blocker: Optional[str] = None
    redirectUri: str
    scopes: List[str] = Field(default_factory=list)


class GmailMessageDetail(BaseModel):
    id: str
    summary: MailMessageSummary
    bodyPreview: str
    headers: Dict[str, str] = Field(default_factory=dict)


class GmailDraftCreateRequest(BaseModel):
    localDraftId: Optional[str] = None
    relatedMessageId: Optional[str] = None
    purpose: str = "reply"
    to: str = ""
    subject: str = ""
    body: str = ""
    tone: str = "professional"


class AdminTaskCreate(BaseModel):
    title: str
    description: str
    category: AdminTaskCategory = "other"
    priority: MissionPriority = "medium"
    status: AdminTaskStatus = "todo"
    source: str = "manual"
    relatedMailDraftId: Optional[str] = None
    relatedMessageId: Optional[str] = None
    assignedAgent: str = "Admin Task Agent"
    approvalRequired: bool = False
    dueAt: Optional[str] = None


class AdminTaskPatch(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[AdminTaskCategory] = None
    priority: Optional[MissionPriority] = None
    status: Optional[AdminTaskStatus] = None
    source: Optional[str] = None
    relatedMailDraftId: Optional[str] = None
    relatedMessageId: Optional[str] = None
    assignedAgent: Optional[str] = None
    approvalRequired: Optional[bool] = None
    dueAt: Optional[str] = None


class MailWorkflowRun(BaseModel):
    id: str
    goal: str
    status: Literal["queued", "running", "completed", "failed"] = "completed"
    provider: MailProviderKind = "gmail"
    messagesReviewed: List[str] = Field(default_factory=list)
    draftsCreated: List[str] = Field(default_factory=list)
    tasksCreated: List[str] = Field(default_factory=list)
    approvalsCreated: List[str] = Field(default_factory=list)
    summary: str
    createdAt: str
    updatedAt: str


class MailAdminReviewRequest(BaseModel):
    goal: str = "Review inbox/admin items and prepare draft-only follow-ups."
    mode: Literal["sample", "manual", "provider"] = "sample"
    maxMessages: int = Field(default=5, ge=1, le=25)


class EcommerceProductIdeaCreate(BaseModel):
    title: str
    niche: str
    productType: str
    platformTargets: List[EcommercePlatform] = Field(default_factory=list)
    targetAudience: str = ""
    trendSignal: str = ""
    problemSolved: str = ""
    uniquenessAngle: str = ""
    estimatedDemand: EcommerceSignalLevel = "unknown"
    competitionLevel: EcommerceSignalLevel = "unknown"
    difficultyScore: int = Field(default=50, ge=1, le=100)
    opportunityScore: int = Field(default=50, ge=1, le=100)
    confidenceScore: int = Field(default=45, ge=1, le=100)
    riskLevel: RiskLevel = "medium"
    status: EcommerceIdeaStatus = "idea"
    sourceType: EcommerceSourceType = "manual"
    createdByAgent: str = "E-Commerce Product Trend Scout"


class EcommerceProductIdea(EcommerceProductIdeaCreate):
    id: str
    createdAt: str
    updatedAt: str


class EcommerceProductIdeaPatch(BaseModel):
    title: Optional[str] = None
    niche: Optional[str] = None
    productType: Optional[str] = None
    platformTargets: Optional[List[EcommercePlatform]] = None
    targetAudience: Optional[str] = None
    trendSignal: Optional[str] = None
    problemSolved: Optional[str] = None
    uniquenessAngle: Optional[str] = None
    estimatedDemand: Optional[EcommerceSignalLevel] = None
    competitionLevel: Optional[EcommerceSignalLevel] = None
    difficultyScore: Optional[int] = Field(default=None, ge=1, le=100)
    opportunityScore: Optional[int] = Field(default=None, ge=1, le=100)
    confidenceScore: Optional[int] = Field(default=None, ge=1, le=100)
    riskLevel: Optional[RiskLevel] = None
    status: Optional[EcommerceIdeaStatus] = None
    sourceType: Optional[EcommerceSourceType] = None
    createdByAgent: Optional[str] = None


class EcommerceNicheCreate(BaseModel):
    name: str
    description: str
    targetAudience: str
    trendSignals: List[str] = Field(default_factory=list)
    demandScore: int = Field(default=50, ge=1, le=100)
    competitionScore: int = Field(default=50, ge=1, le=100)
    profitabilityScore: int = Field(default=50, ge=1, le=100)
    difficultyScore: int = Field(default=50, ge=1, le=100)
    riskScore: int = Field(default=35, ge=1, le=100)
    overallScore: int = Field(default=50, ge=1, le=100)
    recommendedPlatforms: List[EcommercePlatform] = Field(default_factory=list)
    notes: str = ""


class EcommerceNiche(EcommerceNicheCreate):
    id: str
    createdAt: str
    updatedAt: str


class ProductConcept(BaseModel):
    id: str
    productIdeaId: Optional[str] = None
    title: str
    productType: str
    designDirection: str
    mockupDescription: str
    printifyProductSuggestion: str
    variations: List[str] = Field(default_factory=list)
    targetAudience: str
    valueProposition: str
    status: ProductConceptStatus = "concept"
    createdAt: str
    updatedAt: str


class ListingDraft(BaseModel):
    id: str
    productIdeaId: Optional[str] = None
    platform: EcommercePlatform = "etsy"
    title: str
    description: str
    bulletPoints: List[str] = Field(default_factory=list)
    tags: List[str] = Field(default_factory=list)
    seoKeywords: List[str] = Field(default_factory=list)
    priceSuggestion: str = ""
    shippingNotes: str = ""
    imagePromptIdeas: List[str] = Field(default_factory=list)
    status: ListingDraftStatus = "draft"
    approvalRequired: bool = True
    createdAt: str
    updatedAt: str


class PricingAnalysis(BaseModel):
    id: str
    productIdeaId: Optional[str] = None
    platform: EcommercePlatform = "etsy"
    estimatedCost: str
    suggestedPrice: str
    estimatedMargin: str
    pricingTier: PricingTier = "mid"
    assumptions: List[str] = Field(default_factory=list)
    reasoning: str
    createdAt: str
    updatedAt: str


class IPRiskReview(BaseModel):
    id: str
    productIdeaId: Optional[str] = None
    listingDraftId: Optional[str] = None
    riskLevel: Literal["low", "medium", "high", "critical", "unknown"] = "unknown"
    flaggedTerms: List[str] = Field(default_factory=list)
    concerns: List[str] = Field(default_factory=list)
    recommendation: str
    disclaimer: str = "Heuristic screen only. This is not legal advice or a trademark clearance opinion."
    createdAt: str
    updatedAt: str


class EcommerceWorkflowRun(BaseModel):
    id: str
    goal: str
    platformFocus: EcommercePlatformFocus = "all"
    niche: Optional[str] = None
    status: Literal["queued", "running", "completed", "failed"] = "completed"
    generatedIdeas: List[str] = Field(default_factory=list)
    selectedIdeas: List[str] = Field(default_factory=list)
    summary: str
    approvalGateIds: List[str] = Field(default_factory=list)
    createdAt: str
    updatedAt: str


class EcommerceFeedbackCreate(BaseModel):
    relatedIdeaId: Optional[str] = None
    relatedListingDraftId: Optional[str] = None
    feedbackType: EcommerceFeedbackType
    notes: Optional[str] = None


class EcommerceFeedback(EcommerceFeedbackCreate):
    id: str
    createdAt: str


class EcommerceOpportunityScanRequest(BaseModel):
    goal: str = "Find safe e-commerce product ideas and draft listing concepts."
    platformFocus: EcommercePlatformFocus = "all"
    niche: Optional[str] = None
    maxIdeas: int = Field(default=5, ge=1, le=12)
    mode: Literal["placeholder", "manual", "researched", "model_generated"] = "placeholder"


class ModelRouteRequest(BaseModel):
    agentName: str
    taskType: str
    riskLevel: RiskLevel = "low"
    costSensitivity: CostSensitivity = "medium"
    requiredCapabilities: List[str] = Field(default_factory=list)


class ModelRouteDecision(BaseModel):
    id: str
    agentName: str
    taskType: str
    selectedProvider: str
    selectedModel: str
    executionMode: ExecutionMode = "placeholder"
    reason: str
    fallbackUsed: bool
    estimatedCostLevel: CostSensitivity
    riskLevel: RiskLevel
    settingInfluence: Optional[str] = None
    providerHealthAtDecision: Optional[str] = None
    modelAvailabilityAtDecision: Optional[str] = None
    timeoutSeconds: Optional[int] = None
    expectedSpeed: EstimatedSpeed = "unknown"
    expectedQuality: ExpectedQuality = "unknown"
    warning: Optional[str] = None
    modelRole: Optional[ModelRoleName] = None
    costDecision: Optional[str] = None
    estimatedCostUsd: Optional[float] = None
    fallbackReason: Optional[str] = None
    roleConfigInfluence: Optional[str] = None
    costGovernanceInfluence: Optional[str] = None
    createdAt: str


class OllamaModelInfo(BaseModel):
    name: str
    size: Optional[int] = None
    modifiedAt: Optional[str] = None
    provider: str = "ollama-local"
    modelName: Optional[str] = None
    status: ProviderStatus = "connected"
    sizeCategory: ModelSizeCategory = "unknown"
    estimatedSpeed: EstimatedSpeed = "unknown"
    recommendedFor: List[str] = Field(default_factory=list)
    notRecommendedFor: List[str] = Field(default_factory=list)
    localHardwareFit: HardwareFit = "unknown"
    lastBenchmarkedAt: Optional[str] = None
    lastBenchmarkDurationMs: Optional[int] = None
    lastBenchmarkSuccess: Optional[bool] = None
    notes: str = ""


class OllamaHealthResponse(BaseModel):
    status: ProviderStatus
    baseUrl: str
    available: bool
    models: List[OllamaModelInfo] = Field(default_factory=list)
    detail: str


class OllamaGenerateRequest(BaseModel):
    prompt: str = Field(..., min_length=1)
    model: Optional[str] = None
    systemPrompt: Optional[str] = None
    timeoutSeconds: Optional[int] = Field(default=None, ge=1, le=120)


class OllamaGenerateResponse(BaseModel):
    provider: str = "ollama-local"
    model: str
    output: str
    status: Literal["completed", "failed"] = "completed"
    detail: str
    durationMs: Optional[int] = None
    promptCharacters: Optional[int] = None
    outputCharacters: Optional[int] = None
    errorCategory: Optional[str] = None


class OllamaBenchmarkRequest(BaseModel):
    model: str
    prompt: str = "Reply with exactly one short sentence: local benchmark ok."
    timeoutSeconds: int = Field(default=30, ge=1, le=120)


class OllamaBenchmarkResult(BaseModel):
    provider: str = "ollama-local"
    model: str
    durationMs: Optional[int] = None
    success: bool
    outputPreview: str = ""
    error: Optional[str] = None
    errorCategory: Optional[str] = None
    promptCharacters: int = 0
    outputCharacters: int = 0
    recommendation: str = ""
    createdAt: str


class AppSetting(BaseModel):
    id: str
    key: str
    value: Any
    updatedAt: str


class SchemaMigrationRecord(BaseModel):
    id: str
    name: str
    appliedAt: str


class DatabaseStatusResponse(BaseModel):
    databaseConnected: bool
    databasePath: str
    schemaVersion: int
    appliedMigrations: List[SchemaMigrationRecord] = Field(default_factory=list)
    pendingMigrations: List[str] = Field(default_factory=list)
    tableCount: int
    recordCounts: Dict[str, int] = Field(default_factory=dict)
    databaseSizeBytes: int
    lastInitializedAt: Optional[str] = None
    lastBackup: Optional["BackupResponse"] = None
    warnings: List[str] = Field(default_factory=list)


class SystemExportResponse(BaseModel):
    metadata: Dict[str, Any]
    exportedAt: str
    schemaVersion: int
    agents: List["Agent"] = Field(default_factory=list)
    divisions: List["Division"] = Field(default_factory=list)
    runtimeProfiles: List["AgentRuntimeProfile"] = Field(default_factory=list)
    modelProviders: List["ModelProvider"] = Field(default_factory=list)
    tools: List["ToolDefinition"] = Field(default_factory=list)
    toolPermissions: List["ToolPermission"] = Field(default_factory=list)
    toolExecutions: List["ToolExecutionRecord"] = Field(default_factory=list)
    toolAccessDecisions: List["ToolAccessDecision"] = Field(default_factory=list)
    autonomousRunState: Optional["AutonomousRunState"] = None
    autonomousRunCycles: List["AutonomousRunCycle"] = Field(default_factory=list)
    autonomousRoutines: List["AutonomousRoutine"] = Field(default_factory=list)
    openAIProviderSettings: Optional["OpenAIProviderSettings"] = None
    mailDraftTasks: List["MailDraftTask"] = Field(default_factory=list)
    mailProviderStatus: Optional["MailProviderStatus"] = None
    mailMessageSummaries: List["MailMessageSummary"] = Field(default_factory=list)
    mailDrafts: List["MailDraft"] = Field(default_factory=list)
    mailWorkflowRuns: List["MailWorkflowRun"] = Field(default_factory=list)
    adminTasks: List["AdminTask"] = Field(default_factory=list)
    ecommerceIdeas: List["EcommerceProductIdea"] = Field(default_factory=list)
    ecommerceNiches: List["EcommerceNiche"] = Field(default_factory=list)
    productConcepts: List["ProductConcept"] = Field(default_factory=list)
    listingDrafts: List["ListingDraft"] = Field(default_factory=list)
    pricingAnalyses: List["PricingAnalysis"] = Field(default_factory=list)
    ipRiskReviews: List["IPRiskReview"] = Field(default_factory=list)
    ecommerceWorkflowRuns: List["EcommerceWorkflowRun"] = Field(default_factory=list)
    ecommerceFeedback: List["EcommerceFeedback"] = Field(default_factory=list)
    executionSettings: Optional["ExecutionSettings"] = None
    executionRecommendations: List["ExecutionOptimizationRecommendation"] = Field(default_factory=list)
    modelBenchmarkResults: List["OllamaBenchmarkResult"] = Field(default_factory=list)
    missions: List["Mission"] = Field(default_factory=list)
    missionPlans: List["MissionPlan"] = Field(default_factory=list)
    missionSteps: List["MissionStep"] = Field(default_factory=list)
    approvalGates: List["ApprovalGate"] = Field(default_factory=list)
    orchestratorRuns: List["OrchestratorRun"] = Field(default_factory=list)
    agentTasks: List["AgentTask"] = Field(default_factory=list)
    agentExecutions: List["AgentExecutionResult"] = Field(default_factory=list)
    routeDecisions: List["ModelRouteDecision"] = Field(default_factory=list)
    leads: List["BusinessLead"] = Field(default_factory=list)
    digitalPresenceAudits: List["DigitalPresenceAudit"] = Field(default_factory=list)
    websiteAudits: List["WebsiteAudit"] = Field(default_factory=list)
    noWebsiteOpportunities: List["NoWebsiteOpportunity"] = Field(default_factory=list)
    marketProfiles: List["LocalMarketProfile"] = Field(default_factory=list)
    trendItems: List["TrendItem"] = Field(default_factory=list)
    marketOpportunities: List["MarketOpportunity"] = Field(default_factory=list)
    outreachDrafts: List["OutreachDraft"] = Field(default_factory=list)
    leadOutcomes: List["LeadOutcome"] = Field(default_factory=list)
    learningMemory: List["LearningMemory"] = Field(default_factory=list)
    learningInsights: List["LearningInsight"] = Field(default_factory=list)
    scoringAdjustments: List["ScoringAdjustment"] = Field(default_factory=list)
    agentPerformanceSummaries: List["AgentPerformanceSummary"] = Field(default_factory=list)
    agentFeedback: List["AgentFeedback"] = Field(default_factory=list)
    missionFeedback: List["MissionFeedback"] = Field(default_factory=list)
    leadFeedback: List["LeadFeedback"] = Field(default_factory=list)
    recommendationFeedback: List["RecommendationFeedback"] = Field(default_factory=list)
    routeFeedback: List["RouteFeedback"] = Field(default_factory=list)
    slackProviderStatus: Optional["SlackProviderStatus"] = None
    slackChannelMappings: List["SlackChannelMapping"] = Field(default_factory=list)
    slackMessageRecords: List["SlackMessageRecord"] = Field(default_factory=list)
    slackCommandRecords: List["SlackCommandRecord"] = Field(default_factory=list)
    kanbanBoards: List["KanbanBoard"] = Field(default_factory=list)
    kanbanCards: List["KanbanCard"] = Field(default_factory=list)


class BackupResponse(BaseModel):
    success: bool
    backupPath: str
    createdAt: str
    sizeBytes: int


class ResetLocalDataRequest(BaseModel):
    confirmation: str
    createBackup: bool = True


class ResetLocalDataResponse(BaseModel):
    success: bool
    backupPath: Optional[str] = None
    resetAt: str
    warnings: List[str] = Field(default_factory=list)


class IntegrityCheckResponse(BaseModel):
    summaryStatus: IntegrityStatus
    orphanedMissionSteps: List[str] = Field(default_factory=list)
    orphanedApprovalGates: List[str] = Field(default_factory=list)
    orphanedRouteDecisions: List[str] = Field(default_factory=list)
    invalidReferences: List[str] = Field(default_factory=list)
    duplicateSeedRecords: List[str] = Field(default_factory=list)
    missingRequiredDefaults: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)


class ExecutionSettings(BaseModel):
    id: str = "default"
    mode: ExecutionModeSetting = "balanced"
    defaultProvider: str = "deterministic-local"
    defaultModel: str = "local-fallback-rules"
    alfonzoProvider: str = "ollama-local"
    alfonzoModel: str = "llama3.1:8b"
    criticProvider: str = "ollama-local"
    criticModel: str = "llama3.1:8b"
    researchProvider: str = "deterministic-local"
    researchModel: str = "research-rules"
    draftingProvider: str = "deterministic-local"
    draftingModel: str = "draft-rules"
    operationalProvider: str = "deterministic-local"
    operationalModel: str = "operation-rules"
    codingProvider: str = "codex-cli"
    codingModel: str = "Codex CLI"
    alfonzoCloudModel: str = "gpt-5.1"
    criticCloudModel: str = "gpt-5.1"
    fallbackLocalModel: str = "llama3.1:8b"
    enableRealModelForAlfonzo: bool = True
    enableRealModelForCritic: bool = True
    enableRealModelForResearchAgents: bool = False
    enableRealModelForDraftingAgents: bool = False
    enableRealModelForOperationalAgents: bool = False
    enableRealModelForCodingAgents: bool = False
    enableFallbackOnTimeout: bool = True
    enableFallbackOnProviderError: bool = True
    enableFallbackOnModelMissing: bool = True
    enableExecutionLogging: bool = True
    enableOutputPreviewStorage: bool = True
    alfonzoTimeoutSeconds: int = Field(default=90, ge=1, le=300)
    criticTimeoutSeconds: int = Field(default=60, ge=1, le=300)
    researchTimeoutSeconds: int = Field(default=45, ge=1, le=300)
    draftingTimeoutSeconds: int = Field(default=45, ge=1, le=300)
    operationalTimeoutSeconds: int = Field(default=20, ge=1, le=300)
    codingTimeoutSeconds: int = Field(default=90, ge=1, le=300)
    maxConcurrentExecutions: int = Field(default=1, ge=1, le=8)
    maxPromptCharacters: int = Field(default=6000, ge=500, le=50000)
    maxOutputCharacters: int = Field(default=4000, ge=500, le=50000)
    updatedAt: str


class ExecutionSettingsPatch(BaseModel):
    mode: Optional[ExecutionModeSetting] = None
    defaultProvider: Optional[str] = None
    defaultModel: Optional[str] = None
    alfonzoProvider: Optional[str] = None
    alfonzoModel: Optional[str] = None
    criticProvider: Optional[str] = None
    criticModel: Optional[str] = None
    researchProvider: Optional[str] = None
    researchModel: Optional[str] = None
    draftingProvider: Optional[str] = None
    draftingModel: Optional[str] = None
    operationalProvider: Optional[str] = None
    operationalModel: Optional[str] = None
    codingProvider: Optional[str] = None
    codingModel: Optional[str] = None
    alfonzoCloudModel: Optional[str] = None
    criticCloudModel: Optional[str] = None
    fallbackLocalModel: Optional[str] = None
    enableRealModelForAlfonzo: Optional[bool] = None
    enableRealModelForCritic: Optional[bool] = None
    enableRealModelForResearchAgents: Optional[bool] = None
    enableRealModelForDraftingAgents: Optional[bool] = None
    enableRealModelForOperationalAgents: Optional[bool] = None
    enableRealModelForCodingAgents: Optional[bool] = None
    enableFallbackOnTimeout: Optional[bool] = None
    enableFallbackOnProviderError: Optional[bool] = None
    enableFallbackOnModelMissing: Optional[bool] = None
    enableExecutionLogging: Optional[bool] = None
    enableOutputPreviewStorage: Optional[bool] = None
    alfonzoTimeoutSeconds: Optional[int] = Field(default=None, ge=1, le=300)
    criticTimeoutSeconds: Optional[int] = Field(default=None, ge=1, le=300)
    researchTimeoutSeconds: Optional[int] = Field(default=None, ge=1, le=300)
    draftingTimeoutSeconds: Optional[int] = Field(default=None, ge=1, le=300)
    operationalTimeoutSeconds: Optional[int] = Field(default=None, ge=1, le=300)
    codingTimeoutSeconds: Optional[int] = Field(default=None, ge=1, le=300)
    maxConcurrentExecutions: Optional[int] = Field(default=None, ge=1, le=8)
    maxPromptCharacters: Optional[int] = Field(default=None, ge=500, le=50000)
    maxOutputCharacters: Optional[int] = Field(default=None, ge=500, le=50000)


class ExecutionOptimizationRecommendation(BaseModel):
    id: str
    title: str
    recommendation: str
    reason: str
    priority: RecommendationPriority
    relatedAgent: Optional[str] = None
    relatedProvider: Optional[str] = None
    relatedModel: Optional[str] = None
    relatedSetting: Optional[str] = None
    expectedImpact: RecommendationImpact
    createdAt: str


class ExecutionStatus(BaseModel):
    currentMode: ExecutionModeSetting
    backendConnected: bool = True
    databaseConnected: bool = True
    schemaVersion: Optional[int] = None
    databaseWarningCount: int = 0
    ollamaConnected: bool
    availableOllamaModels: List[OllamaModelInfo] = Field(default_factory=list)
    configuredProviders: List[ModelProvider] = Field(default_factory=list)
    activeExecutions: int = 0
    recentRealModelCount: int = 0
    recentFallbackCount: int = 0
    recentTimeoutCount: int = 0
    recentFailureCount: int = 0
    averageExecutionDurationMs: Optional[int] = None
    lastExecutionAt: Optional[str] = None
    recommendedMode: ExecutionModeSetting = "balanced"
    recommendedChanges: List[str] = Field(default_factory=list)
    warnings: List[str] = Field(default_factory=list)
    healthSummary: str = ""


class AlfonzoStatus(BaseModel):
    currentExecutionMode: ExecutionMode
    selectedProvider: str
    selectedModel: str
    providerHealth: ProviderStatus
    realModelEnabled: bool
    fallbackActive: bool
    fallbackReason: Optional[str] = None
    lastExecutionMode: Optional[ExecutionMode] = None
    lastExecutionDurationMs: Optional[int] = None
    lastError: Optional[str] = None
    cloudAllowed: bool = False
    localAllowed: bool = True
    currentMode: ExecutionModeSetting
    routeReason: str
    settingInfluence: Optional[str] = None
    recommendedAction: str
    updatedAt: str


class AgentExecutionRequest(BaseModel):
    agentName: str
    division: str
    taskType: str
    prompt: str = Field(..., min_length=1)
    missionPlanId: Optional[str] = None
    missionStepId: Optional[str] = None
    riskLevel: RiskLevel = "low"
    requiredCapabilities: List[str] = Field(default_factory=list)
    context: Dict[str, Any] = Field(default_factory=dict)


class AgentExecutionResult(BaseModel):
    id: str
    agentName: str
    division: str
    taskType: str
    input: Dict[str, Any] = Field(default_factory=dict)
    inputPreview: str = ""
    output: Dict[str, Any] = Field(default_factory=dict)
    outputPreview: str = ""
    executionMode: ExecutionMode
    selectedProvider: str
    selectedModel: str
    fallbackUsed: bool
    fallbackReason: Optional[str] = None
    routeReason: str
    settingInfluence: Optional[str] = None
    startedAt: str
    completedAt: Optional[str] = None
    durationMs: Optional[int] = None
    timeoutSeconds: Optional[int] = None
    modelRole: Optional[ModelRoleName] = None
    costDecision: Optional[str] = None
    estimatedCostUsd: Optional[float] = None
    usageLedgerEntryId: Optional[str] = None
    status: AgentExecutionStatus = "completed"
    missionPlanId: Optional[str] = None
    missionStepId: Optional[str] = None
    error: Optional[str] = None
    createdAt: Optional[str] = None


class Division(BaseModel):
    id: str
    name: str
    description: str
    status: DivisionStatus = "idle"
    agents: List[str]
    activeMissionCount: int = 0
    completedMissionCount: int = 0
    requiresSetup: bool = False
    createdAt: str
    updatedAt: str


class AgentFeedbackCreate(BaseModel):
    agentName: str
    division: str
    missionPlanId: Optional[str] = None
    missionStepId: Optional[str] = None
    relatedLeadId: Optional[str] = None
    relatedRouteDecisionId: Optional[str] = None
    rating: AgentFeedbackRating
    feedbackText: Optional[str] = None


class AgentFeedback(AgentFeedbackCreate):
    id: str
    createdAt: str


class MissionFeedbackCreate(BaseModel):
    missionPlanId: str
    rating: MissionFeedbackRating
    feedbackText: Optional[str] = None


class MissionFeedback(MissionFeedbackCreate):
    id: str
    createdAt: str


class LeadFeedbackCreate(BaseModel):
    leadId: str
    feedbackType: LeadFeedbackType
    notes: Optional[str] = None


class LeadFeedback(LeadFeedbackCreate):
    id: str
    createdAt: str


class RecommendationFeedbackCreate(BaseModel):
    recommendationText: str
    userDecision: RecommendationDecision
    relatedLeadId: Optional[str] = None
    relatedMissionPlanId: Optional[str] = None
    relatedOpportunityId: Optional[str] = None
    reason: Optional[str] = None


class RecommendationFeedback(RecommendationFeedbackCreate):
    id: str
    createdAt: str


class RouteFeedbackCreate(BaseModel):
    routeDecisionId: str
    agentName: str
    selectedProvider: str
    selectedModel: str
    taskType: str
    rating: RouteFeedbackRating
    notes: Optional[str] = None


class RouteFeedback(RouteFeedbackCreate):
    id: str
    createdAt: str


class LearningInsight(BaseModel):
    id: str
    title: str
    insight: str
    relatedDivision: Optional[str] = None
    relatedAgent: Optional[str] = None
    relatedCity: Optional[str] = None
    relatedCategory: Optional[str] = None
    sourceType: LearningSourceType
    confidence: int = Field(ge=1, le=100)
    impactScore: int = Field(ge=1, le=100)
    recommendedAction: str
    sourceQuality: Optional[Literal["high", "medium", "low"]] = None
    basedOnRealData: bool = False
    sampleDataInfluence: Optional[str] = None
    confidenceReason: Optional[str] = None
    createdAt: str


class ScoringAdjustmentPatch(BaseModel):
    active: Optional[bool] = None
    adjustmentValue: Optional[int] = None
    reason: Optional[str] = None
    confidence: Optional[int] = Field(default=None, ge=1, le=100)


class ScoringAdjustment(BaseModel):
    id: str
    division: Optional[str] = None
    city: Optional[str] = None
    category: Optional[str] = None
    agentName: Optional[str] = None
    factorName: str
    adjustmentValue: int
    reason: str
    confidence: int = Field(ge=1, le=100)
    active: bool = True
    createdAt: str
    updatedAt: str


class AgentPerformanceSummary(BaseModel):
    id: str
    agentName: str
    division: str
    totalTasks: int
    successfulTasks: int
    failedTasks: int
    usefulFeedbackCount: int
    negativeFeedbackCount: int
    averageQualityScore: int = Field(ge=1, le=100)
    commonIssues: List[str]
    strengths: List[str]
    recommendedChanges: List[str]
    updatedAt: str
