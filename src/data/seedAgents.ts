import type { Agent } from "../types/mission";

const now = new Date().toISOString();

export const seedAgents: Agent[] = [
  {
    id: "operator",
    name: "Operator Agent",
    role: "Boss agent for strategy, triage, approvals, and mission shaping.",
    status: "idle",
    lastActivity: now,
    capabilityTags: ["strategy", "triage", "approval", "planning"],
  },
  {
    id: "news-intel",
    name: "News / Intel Agent",
    role: "Monitors news, feeds, narratives, and external signals.",
    status: "idle",
    lastActivity: now,
    capabilityTags: ["rss", "alerts", "intel", "summaries"],
  },
  {
    id: "research",
    name: "Research Agent",
    role: "Turns questions into sourced briefs, comparisons, and options.",
    status: "idle",
    lastActivity: now,
    capabilityTags: ["web", "sources", "analysis", "briefs"],
  },
  {
    id: "builder",
    name: "Builder Agent",
    role: "Executes coding, scaffolding, testing, and local tool work.",
    status: "idle",
    lastActivity: now,
    capabilityTags: ["codex", "code", "tests", "tauri"],
  },
  {
    id: "critic-risk",
    name: "Critic / Risk Agent",
    role: "Challenges plans, finds failure modes, and demands evidence.",
    status: "idle",
    lastActivity: now,
    capabilityTags: ["risk", "review", "guardrails", "skepticism"],
  },
  {
    id: "ecommerce",
    name: "E-Commerce Agent",
    role: "Prepares product listings, marketplace ops, and fulfillment tasks.",
    status: "idle",
    lastActivity: now,
    capabilityTags: ["shopify", "etsy", "printify", "catalog"],
  },
  {
    id: "automation",
    name: "Automation Agent",
    role: "Designs workflow automations and n8n execution plans.",
    status: "idle",
    lastActivity: now,
    capabilityTags: ["n8n", "webhooks", "schedules", "ops"],
  },
  {
    id: "finance-watcher",
    name: "Finance Watcher Agent",
    role: "Tracks markets, portfolio signals, risk, and approvals.",
    status: "idle",
    lastActivity: now,
    capabilityTags: ["markets", "watchlists", "risk", "alerts"],
  },
  {
    id: "memory",
    name: "Memory Agent",
    role: "Maintains decisions, preferences, constraints, and operating doctrine.",
    status: "idle",
    lastActivity: now,
    capabilityTags: ["memory", "decisions", "context", "doctrine"],
  },
];
