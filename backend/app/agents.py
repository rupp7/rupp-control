from datetime import datetime, timezone

from .models import Agent


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_agent_registry() -> list[Agent]:
    now = now_iso()
    return [
        Agent(id="operator", name="Alfonzo", role="Operational head for strategy, delegation, approvals, and final judgment.", lastActivity=now, capabilityTags=["strategy", "delegation", "approval", "execution"]),
        Agent(id="news-intel", name="News / Intel Agent", role="Monitors news, feeds, narratives, and external signals.", lastActivity=now, capabilityTags=["rss", "alerts", "intel", "summaries"]),
        Agent(id="research", name="Research Agent", role="Turns questions into sourced briefs, comparisons, and options.", lastActivity=now, capabilityTags=["web", "sources", "analysis", "briefs"]),
        Agent(id="builder", name="Builder Agent", role="Executes coding, scaffolding, testing, and local tool work.", lastActivity=now, capabilityTags=["codex", "code", "tests", "tauri"]),
        Agent(id="critic-risk", name="Critic / Risk Agent", role="Challenges plans, finds failure modes, and demands evidence.", lastActivity=now, capabilityTags=["risk", "review", "guardrails", "skepticism"]),
        Agent(id="ecommerce", name="E-Commerce Agent", role="Prepares product listings, marketplace ops, and fulfillment tasks.", lastActivity=now, capabilityTags=["shopify", "etsy", "printify", "catalog"]),
        Agent(id="automation", name="Automation Agent", role="Designs workflow automations and n8n execution plans.", lastActivity=now, capabilityTags=["n8n", "webhooks", "schedules", "ops"]),
        Agent(id="finance-watcher", name="Finance Watcher Agent", role="Tracks markets, portfolio signals, risk, and approvals.", lastActivity=now, capabilityTags=["markets", "watchlists", "risk", "alerts"]),
        Agent(id="memory", name="Memory Agent", role="Maintains decisions, preferences, constraints, and operating doctrine.", lastActivity=now, capabilityTags=["memory", "decisions", "context", "doctrine"]),
        Agent(id="local-business-scout", name="Local Business Scout", role="Finds local businesses that may need marketing, web, SEO, automation, or web services.", lastActivity=now, capabilityTags=["local leads", "niche filtering", "opportunity scoring", "public info"]),
        Agent(id="web-audit", name="Web Audit Agent", role="Reviews business websites and identifies improvement opportunities.", lastActivity=now, capabilityTags=["web audit", "mobile UX", "SEO basics", "conversion"]),
        Agent(id="social-audit", name="Social Media Audit Agent", role="Reviews public social presence for consistency, branding, engagement, and content strategy.", lastActivity=now, capabilityTags=["social audit", "branding", "engagement", "content"]),
        Agent(id="offer-strategy", name="Offer Strategy Agent", role="Converts business weaknesses into practical service offers.", lastActivity=now, capabilityTags=["offers", "local SEO", "funnels", "packages"]),
        Agent(id="outreach", name="Outreach Agent", role="Writes personalized outreach messages and follow-ups. Drafts only until approved.", lastActivity=now, capabilityTags=["email draft", "DM draft", "pitch", "follow-up"]),
        Agent(id="mail", name="Mail Agent", role="Future email integration for drafts, replies, labels, and approved sends.", lastActivity=now, capabilityTags=["email", "replies", "labels", "approved sends"]),
        Agent(id="market-trends", name="Market Trends Agent", role="Tracks business and marketing trends, seasonal opportunities, competitors, and demand.", lastActivity=now, capabilityTags=["trends", "niches", "competitors", "demand"]),
    ]
