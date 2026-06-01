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
        Agent(id="ecommerce-trend-scout", name="E-Commerce Product Trend Scout", role="Finds product and niche signals for Etsy, Printify, Shopify, dropshipping, and digital products.", lastActivity=now, capabilityTags=["product trends", "niche signals", "platform fit", "draft only"]),
        Agent(id="niche-validation", name="Niche Validation Agent", role="Scores demand, competition, profitability, difficulty, and platform fit for product niches.", lastActivity=now, capabilityTags=["niche validation", "demand", "competition", "profitability"]),
        Agent(id="dropshipping-research", name="AI Dropshipping Research Agent", role="Evaluates dropshipping angles in research mode without contacting suppliers or placing orders.", lastActivity=now, capabilityTags=["dropshipping", "supplier risk", "fulfillment", "research"]),
        Agent(id="printify-concept", name="Printify Product Concept Agent", role="Creates print-on-demand product concepts and mockup directions. No live product creation.", lastActivity=now, capabilityTags=["printify", "POD", "concepts", "mockups"]),
        Agent(id="etsy-listing-draft", name="Etsy Listing Draft Agent", role="Creates Etsy listing drafts, tags, and copy. Publishing is disabled until approved integration.", lastActivity=now, capabilityTags=["etsy", "listing draft", "SEO", "approval"]),
        Agent(id="shopify-planning", name="Shopify Store Planning Agent", role="Plans Shopify store structure, product pages, and launch steps without changing live stores.", lastActivity=now, capabilityTags=["shopify", "store planning", "product pages", "draft only"]),
        Agent(id="ecommerce-pricing", name="E-Commerce Pricing Agent", role="Creates pricing and margin estimates for draft product ideas.", lastActivity=now, capabilityTags=["pricing", "margin", "fees", "assumptions"]),
        Agent(id="seo-tags", name="SEO Tags Agent", role="Creates marketplace SEO keywords, tags, and search positioning drafts.", lastActivity=now, capabilityTags=["SEO", "keywords", "tags", "marketplace"]),
        Agent(id="ip-risk", name="IP / Trademark Risk Agent", role="Runs heuristic IP and trademark risk screens. Not legal advice.", lastActivity=now, capabilityTags=["IP risk", "trademark heuristic", "policy", "review"]),
        Agent(id="ecommerce-critic", name="E-Commerce Critic Agent", role="Reviews product ideas for commodity risk, weak demand, low margin, and unsafe external actions.", lastActivity=now, capabilityTags=["commerce risk", "quality review", "guardrails", "profit"]),
        Agent(id="automation", name="Automation Agent", role="Designs workflow automations and n8n execution plans.", lastActivity=now, capabilityTags=["n8n", "webhooks", "schedules", "ops"]),
        Agent(id="finance-watcher", name="Finance Watcher Agent", role="Tracks markets, portfolio signals, risk, and approvals.", lastActivity=now, capabilityTags=["markets", "watchlists", "risk", "alerts"]),
        Agent(id="memory", name="Memory Agent", role="Maintains decisions, preferences, constraints, and operating doctrine.", lastActivity=now, capabilityTags=["memory", "decisions", "context", "doctrine"]),
        Agent(id="local-business-scout", name="Florida Local Business Scout", role="Finds and organizes business opportunities in Jacksonville, Tallahassee, Orlando, and Tampa.", lastActivity=now, capabilityTags=["Florida leads", "niche filtering", "opportunity scoring", "source labels"]),
        Agent(id="digital-presence", name="Digital Presence Detective", role="Classifies website, social, Google Business, contact funnel, booking, and brand consistency signals.", lastActivity=now, capabilityTags=["presence audit", "website status", "social status", "lead funnel"]),
        Agent(id="web-audit", name="Web Audit Agent", role="Reviews business websites and identifies improvement opportunities.", lastActivity=now, capabilityTags=["web audit", "mobile UX", "SEO basics", "conversion"]),
        Agent(id="no-website", name="No-Website Opportunity Agent", role="Scores businesses with missing or unknown websites and recommends starter digital presence offers.", lastActivity=now, capabilityTags=["starter website", "landing page", "local SEO", "uncertainty"]),
        Agent(id="social-audit", name="Social Media Audit Agent", role="Reviews public social presence for consistency, branding, engagement, and content strategy.", lastActivity=now, capabilityTags=["social audit", "branding", "engagement", "content"]),
        Agent(id="offer-strategy", name="Offer Strategy Agent", role="Converts business weaknesses into practical service offers.", lastActivity=now, capabilityTags=["offers", "local SEO", "funnels", "packages"]),
        Agent(id="service-asset-builder", name="Service Asset Builder Agent", role="Creates local service briefs, landing page drafts, homepage outlines, social starter plans, and implementation checklists.", lastActivity=now, capabilityTags=["website brief", "landing page", "service assets", "draft only"]),
        Agent(id="qa-test", name="QA/Test Agent", role="Tests and verifies agent-produced artifacts before Alfonzo reviews them.", lastActivity=now, capabilityTags=["QA", "artifact review", "CTA", "hallucination checks"]),
        Agent(id="outreach", name="Outreach Agent", role="Writes personalized outreach messages and follow-ups. Drafts only until approved.", lastActivity=now, capabilityTags=["email draft", "DM draft", "pitch", "follow-up"]),
        Agent(id="mail", name="Mail Agent", role="Future email integration for drafts, replies, labels, and approved sends.", lastActivity=now, capabilityTags=["email", "replies", "labels", "approved sends"]),
        Agent(id="mail-triage", name="Mail Triage Agent", role="Classifies inbox summaries, urgency, and action requirements when mail is configured or sample data is imported.", lastActivity=now, capabilityTags=["email triage", "importance", "categories", "action required"]),
        Agent(id="email-draft", name="Email Draft Agent", role="Creates local email reply drafts. Sending is blocked until approval and provider configuration.", lastActivity=now, capabilityTags=["reply drafts", "tone", "approval", "local drafts"]),
        Agent(id="follow-up", name="Follow-Up Agent", role="Tracks follow-up obligations and prepares reminder tasks.", lastActivity=now, capabilityTags=["follow-up", "reminders", "client admin"]),
        Agent(id="admin-task", name="Admin Task Agent", role="Creates local admin tasks, reminders, and action lists from inbox/admin context.", lastActivity=now, capabilityTags=["tasks", "admin", "scheduling", "reminders"]),
        Agent(id="inbox-summary", name="Inbox Summary Agent", role="Summarizes mail messages and highlights what needs attention.", lastActivity=now, capabilityTags=["inbox summary", "digest", "prioritization"]),
        Agent(id="outreach-review", name="Outreach Review Agent", role="Reviews outbound drafts for clarity, tone, risk, and approval requirements.", lastActivity=now, capabilityTags=["draft review", "tone", "risk", "outreach"]),
        Agent(id="mail-risk", name="Mail Risk / Compliance Agent", role="Blocks unsafe sending, sensitive content, and external actions without approval.", lastActivity=now, capabilityTags=["mail risk", "compliance", "approval gates"]),
        Agent(id="market-trends", name="Market Trends Agent", role="Tracks business and marketing trends, seasonal opportunities, competitors, and demand.", lastActivity=now, capabilityTags=["trends", "niches", "competitors", "demand"]),
        Agent(id="learning-memory", name="Learning Memory Engine", role="Stores lead outcomes, city/category patterns, agent lessons, and scoring improvements over time.", lastActivity=now, capabilityTags=["learning", "outcomes", "patterns", "scoring"]),
    ]
