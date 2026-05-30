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
  bestNextMove: string;
  suggestedAgentId: string;
  riskLevel: RiskLevel;
  approvalRequired: boolean;
  suggestedMission: Omit<Mission, "id" | "createdAt" | "updatedAt" | "status">;
}
