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
