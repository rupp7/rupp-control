import type {
  Agent,
  MemoryNote,
  Mission,
  MissionCategory,
  MissionPriority,
  OperatorAssessment,
  RiskLevel,
} from "../types/mission";
import type { ServiceHealth } from "./types";
import { timestamp } from "../utils/time";

export interface OperatorDecisionInput {
  userCommand: string;
  currentMissions: Mission[];
  currentAgents: Agent[];
  memoryNotes: MemoryNote[];
  systemStatus: ServiceHealth[];
}

function includesAny(input: string, terms: string[]): boolean {
  return terms.some((term) => input.includes(term));
}

function normalizeCommand(command: string): string {
  return command.trim().replace(/\s+/g, " ");
}

function classifyCategory(command: string): MissionCategory {
  if (includesAny(command, ["code", "build", "bug", "app", "tauri", "react", "typescript", "test"])) return "coding";
  if (includesAny(command, ["shopify", "etsy", "printify", "listing", "product", "store", "ecommerce"])) {
    return "ecommerce";
  }
  if (
    includesAny(command, [
      "local business",
      "businesses",
      "lead",
      "leads",
      "web services",
      "social media marketing",
      "local seo",
      "outreach",
      "website audit",
      "social audit",
    ])
  ) {
    return "local_business";
  }
  if (includesAny(command, ["stock", "trade", "trading", "market", "portfolio", "finance", "crypto", "option"])) {
    return "finance";
  }
  if (includesAny(command, ["news", "rss", "intel", "headline", "monitor"])) return "news";
  if (includesAny(command, ["n8n", "workflow", "automate", "automation", "webhook"])) return "automation";
  if (includesAny(command, ["research", "compare", "source", "investigate", "brief"])) return "research";
  if (includesAny(command, ["plan", "strategy", "roadmap", "mission", "draft"])) return "planning";
  if (includesAny(command, ["remember", "note", "memory", "decision"])) return "planning";
  return "other";
}

function agentIdForCategory(category: MissionCategory): string {
  const map: Record<MissionCategory, string> = {
    research: "research",
    coding: "builder",
    ecommerce: "ecommerce",
    finance: "finance-watcher",
    news: "news-intel",
    automation: "automation",
    local_business: "local-business-scout",
    planning: "operator",
    other: "critic-risk",
  };

  return map[category];
}

function isDraftOnly(command: string): boolean {
  return includesAny(command, ["draft", "prepare", "outline", "plan", "summarize", "summary", "classify", "local note"]);
}

function requiresApproval(command: string): boolean {
  return includesAny(command, [
    "execute trade",
    "place trade",
    "buy stock",
    "sell stock",
    "buy crypto",
    "sell crypto",
    "post listing",
    "publish listing",
    "publish",
    "send email",
    "send message",
    "send sms",
    "dm ",
    "spend",
    "pay ",
    "paid api",
    "purchase",
    "make purchase",
    "delete file",
    "delete files",
    "remove file",
    "production setting",
    "change production",
    "deploy to production",
  ]);
}

function classifyRisk(command: string, category: MissionCategory, approvalRequired: boolean): RiskLevel {
  if (approvalRequired) return "critical";
  if (category === "finance" && !isDraftOnly(command)) return "high";
  if (category === "ecommerce" && !isDraftOnly(command)) return "high";
  if (includesAny(command, ["production", "launch", "customer", "credential", "secret"])) return "high";
  if (
    category === "coding" ||
    category === "automation" ||
    category === "ecommerce" ||
    category === "finance" ||
    category === "local_business"
  ) {
    return "medium";
  }
  return "low";
}

function priorityForRisk(riskLevel: RiskLevel, command: string): MissionPriority {
  if (riskLevel === "critical") return "critical";
  if (riskLevel === "high") return "high";
  if (includesAny(command, ["urgent", "asap", "today", "now"])) return "high";
  if (riskLevel === "medium") return "medium";
  return "low";
}

function toolsForCategory(category: MissionCategory, systemStatus: ServiceHealth[]): string[] {
  const localTools = ["Local mission queue", "Activity log", "Approval gate"];
  const toolMap: Record<MissionCategory, string[]> = {
    research: ["Research Agent", "Source checklist"],
    coding: ["Builder Agent", "Codex service stub", "TypeScript build"],
    ecommerce: ["E-Commerce service stub", "Marketplace policy checklist"],
    finance: ["Finance service stub", "Risk checklist"],
    news: ["News / RSS service stub", "Intel brief template"],
    automation: ["n8n service stub", "Workflow checklist"],
    local_business: [
      "Local Business Scout",
      "Web Audit Agent",
      "Social Media Audit Agent",
      "Offer Strategy Agent",
      "Outreach Agent",
      "Mail approval gate",
    ],
    planning: ["Alfonzo doctrine", "Memory notes"],
    other: ["Critic / Risk Agent", "Clarification checklist"],
  };
  const configuredServices = systemStatus
    .filter((service) => service.status === "connected")
    .map((service) => `${service.label} connected`);

  return [...localTools, ...toolMap[category], ...configuredServices];
}

function blockersForInput(input: OperatorDecisionInput, category: MissionCategory, approvalRequired: boolean): string[] {
  const blockers: string[] = [];
  const command = input.userCommand.trim();
  const activeSimilarMission = input.currentMissions.find(
    (mission) => mission.category === category && !["completed", "failed", "rejected"].includes(mission.status),
  );

  if (command.length < 24) blockers.push("Command is vague: missing target, constraint, or deliverable.");
  if (approvalRequired) blockers.push("Explicit approval required before external or irreversible execution.");
  if (activeSimilarMission) blockers.push(`Existing active ${category} mission may conflict: ${activeSimilarMission.title}.`);
  if (input.memoryNotes.length === 0) blockers.push("No memory notes available for user preferences or constraints.");

  return blockers;
}

function objectiveForCategory(command: string, category: MissionCategory): string {
  const objectiveMap: Record<MissionCategory, string> = {
    research: "Produce a sourced research brief with concrete options and unresolved questions.",
    coding: "Deliver a scoped code change while preserving existing Mission Control workflows.",
    ecommerce: "Prepare marketplace work as a draft unless explicit approval is granted for posting.",
    finance: "Analyze finance signals without executing trades or moving money.",
    news: "Monitor and summarize relevant intel without creating external side effects.",
    automation: "Design an automation workflow with approval gates before activation.",
    local_business:
      "Scan for local business opportunities, audit weaknesses, draft offers, and stop before any outreach is sent.",
    planning: "Convert the request into an executable mission with constraints and success criteria.",
    other: "Clarify the objective and reduce ambiguity before assigning execution.",
  };

  if (command.length < 24) return "Clarify the request enough to create a real mission.";
  return objectiveMap[category];
}

function assessmentText(command: string, category: MissionCategory, approvalRequired: boolean): string {
  if (command.length < 24) {
    return "Too vague. A weak input creates weak execution. Define the target, constraint, and expected output.";
  }
  if (approvalRequired) {
    return "This touches a guarded action. Drafting is allowed; execution waits for explicit approval.";
  }
  if (category === "news" || category === "planning") {
    return "Low-friction local work. Keep it bounded and log the result.";
  }
  return "Usable, but it needs a bounded deliverable, owner, and stop condition before execution.";
}

function nextActionForRisk(riskLevel: RiskLevel, approvalRequired: boolean): string {
  if (approvalRequired) return "Create a mission in needs-approval state and block execution until approved.";
  if (riskLevel === "high") return "Create a mission, prepare the draft or analysis, and stop before external effects.";
  if (riskLevel === "medium") return "Create a scoped mission and run only local reversible work.";
  return "Create the mission and proceed with local planning, drafting, or summarization.";
}

export function assessOperatorCommand(input: OperatorDecisionInput): OperatorAssessment {
  const conciseCommand = normalizeCommand(input.userCommand);
  const normalized = conciseCommand.toLowerCase();
  const category = classifyCategory(normalized);
  const approvalRequired = requiresApproval(normalized);
  const riskLevel = classifyRisk(normalized, category, approvalRequired);
  const priority = priorityForRisk(riskLevel, normalized);
  const assignedAgentId = agentIdForCategory(category);
  const assignedAgent = input.currentAgents.find((agent) => agent.id === assignedAgentId) ?? input.currentAgents[0];
  const blockers = blockersForInput(input, category, approvalRequired);
  const objective = objectiveForCategory(normalized, category);
  const recommendedMission =
    conciseCommand.length > 72 ? `${conciseCommand.slice(0, 69)}...` : conciseCommand || "Clarify mission objective";
  const nextAction = nextActionForRisk(riskLevel, approvalRequired);

  return {
    id: crypto.randomUUID(),
    command: input.userCommand,
    createdAt: timestamp(),
    brutalAssessment: assessmentText(conciseCommand, category, approvalRequired),
    objective,
    recommendedMission,
    assignedAgent: assignedAgent?.name ?? "Alfonzo",
    priority,
    riskLevel,
    approvalRequired,
    requiredTools: toolsForCategory(category, input.systemStatus),
    blockers,
    nextAction,
    reason: approvalRequired
      ? "The command matches autonomy guardrails for money, publishing, messaging, deletion, production, or trading."
      : "The command can be converted into a local supervised mission without external execution.",
    executionMode: "deterministic_fallback",
    selectedProvider: "browser-local",
    selectedModel: "rule-based-triage",
    routeReason: "Backend unavailable. Browser-local deterministic triage was used instead of a real model.",
    suggestedMission: {
      title: recommendedMission,
      description: `${objective} Alfonzo next action: ${nextAction}${
        blockers.length > 0 ? ` Blockers: ${blockers.join(" ")}` : ""
      }`,
      priority,
      assignedAgentId: assignedAgent?.id ?? "operator",
      category,
      requiresApproval: approvalRequired,
    },
  };
}
