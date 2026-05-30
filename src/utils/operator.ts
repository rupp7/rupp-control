import type {
  Agent,
  MissionCategory,
  MissionPriority,
  OperatorAssessment,
  RiskLevel,
} from "../types/mission";
import { timestamp } from "./time";

function includesAny(input: string, terms: string[]): boolean {
  return terms.some((term) => input.includes(term));
}

function pickCategory(command: string): MissionCategory {
  if (includesAny(command, ["code", "build", "bug", "app", "tauri", "react"])) return "coding";
  if (includesAny(command, ["shopify", "etsy", "printify", "listing", "store"])) return "ecommerce";
  if (includesAny(command, ["stock", "trade", "market", "portfolio", "finance"])) return "finance";
  if (includesAny(command, ["news", "rss", "intel", "headline"])) return "news";
  if (includesAny(command, ["n8n", "workflow", "automate", "automation"])) return "automation";
  if (includesAny(command, ["research", "compare", "source", "investigate"])) return "research";
  if (includesAny(command, ["plan", "strategy", "roadmap"])) return "planning";
  return "other";
}

function pickAgentId(category: MissionCategory): string {
  const map: Record<MissionCategory, string> = {
    research: "research",
    coding: "builder",
    ecommerce: "ecommerce",
    finance: "finance-watcher",
    news: "news-intel",
    automation: "automation",
    planning: "operator",
    other: "critic-risk",
  };

  return map[category];
}

function pickRisk(command: string, category: MissionCategory): RiskLevel {
  if (includesAny(command, ["trade", "delete", "send email", "post listing", "purchase", "paid api"])) {
    return "critical";
  }

  if (category === "finance" || category === "ecommerce" || includesAny(command, ["production", "launch"])) {
    return "high";
  }

  if (category === "automation" || category === "coding") return "medium";
  return "low";
}

function pickPriority(riskLevel: RiskLevel): MissionPriority {
  if (riskLevel === "critical") return "critical";
  if (riskLevel === "high") return "high";
  if (riskLevel === "medium") return "medium";
  return "low";
}

export function assessOperatorCommand(command: string, agents: Agent[]): OperatorAssessment {
  const normalized = command.trim().toLowerCase();
  const category = pickCategory(normalized);
  const suggestedAgentId = pickAgentId(category);
  const riskLevel = pickRisk(normalized, category);
  const approvalRequired =
    riskLevel === "critical" ||
    includesAny(normalized, ["trade", "post", "send", "delete", "paid", "publish"]);
  const agent = agents.find((candidate) => candidate.id === suggestedAgentId) ?? agents[0];
  const conciseCommand = command.trim().replace(/\s+/g, " ");

  return {
    id: crypto.randomUUID(),
    command,
    createdAt: timestamp(),
    brutalAssessment:
      conciseCommand.length < 24
        ? "Too vague. A weak input creates weak execution. Define the target, constraint, and expected output."
        : "Usable, but it still needs a bounded deliverable and a hard stop condition before execution.",
    bestNextMove: `Turn this into a scoped ${category} mission with one owner, one deliverable, and an approval checkpoint if money, reputation, or files are at risk.`,
    suggestedAgentId: agent.id,
    riskLevel,
    approvalRequired,
    suggestedMission: {
      title: conciseCommand.length > 72 ? `${conciseCommand.slice(0, 69)}...` : conciseCommand,
      description: `Operator-derived mission from command: "${conciseCommand}". Define success criteria, gather evidence, and report next actions before irreversible execution.`,
      priority: pickPriority(riskLevel),
      assignedAgentId: agent.id,
      category,
      requiresApproval: approvalRequired,
    },
  };
}
