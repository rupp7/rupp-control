from __future__ import annotations

from typing import List, Literal, Optional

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
    location: str
    websiteUrl: Optional[str] = None
    socialUrls: List[str] = []
    contactEmail: Optional[str] = None
    phone: Optional[str] = None
    source: Literal["sample", "manual", "public_website", "public_social", "local_directory", "referral"] = "manual"
    weaknesses: List[str] = []
    suggestedOffer: str = ""
    opportunityScore: int = Field(default=3, ge=1, le=5)
    assignedAgent: str = "Local Business Scout"
    approvalRequirement: ApprovalRequirement = "approval_required_before_contact"


class BusinessLead(BusinessLeadCreate):
    id: str
    status: LeadStatus = "discovered"
    outreachDraft: Optional[OutreachDraft] = None
    createdAt: str
    updatedAt: str


class WorkflowRun(BaseModel):
    id: str
    workflowName: str
    status: Literal["queued", "running", "completed", "failed"] = "completed"
    createdAt: str
    updatedAt: str
    logs: List[ActivityLogEntry]
    createdLeadIds: List[str]
