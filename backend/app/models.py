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
ProviderStatus = Literal["connected", "disconnected", "not_configured"]
DivisionStatus = Literal["active", "idle", "needs_setup", "disabled"]
ExecutionMode = Literal["real_model", "deterministic_fallback", "placeholder", "failed"]
AgentFeedbackRating = Literal["excellent", "useful", "not_useful", "wrong", "risky", "low_quality"]
MissionFeedbackRating = Literal["excellent", "useful", "not_useful", "failed", "too_manual", "too_risky"]
LeadFeedbackType = Literal["good_lead", "bad_lead", "contact_later", "high_potential", "low_budget", "bad_fit", "wrong_category", "duplicate", "too_risky", "not_enough_info"]
RecommendationDecision = Literal["accepted", "rejected", "modified", "ignored"]
RouteFeedbackRating = Literal["good_route", "bad_route", "too_expensive", "too_weak", "too_slow", "failed"]
LearningSourceType = Literal["feedback", "lead_outcomes", "mission_results", "agent_performance", "route_performance", "scoring_pattern", "boss_agent_review"]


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
    executionResultId: Optional[str] = None
    routeReason: Optional[str] = None
    error: Optional[str] = None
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
    createdAt: str


class OllamaModelInfo(BaseModel):
    name: str
    size: Optional[int] = None
    modifiedAt: Optional[str] = None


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
    output: Dict[str, Any] = Field(default_factory=dict)
    executionMode: ExecutionMode
    selectedProvider: str
    selectedModel: str
    fallbackUsed: bool
    routeReason: str
    startedAt: str
    completedAt: Optional[str] = None
    status: Literal["completed", "failed"] = "completed"
    missionPlanId: Optional[str] = None
    missionStepId: Optional[str] = None
    error: Optional[str] = None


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
