from __future__ import annotations

from typing import Dict, List

from .models import MarketOpportunity, Mission, MissionCreate, OpportunityCategory, ResearchRun, TrendItem
from .research_sources import default_sources, fetch_trends_from_sources
from .storage import SQLiteStore
from .utils import make_log, new_id, now_iso


CATEGORY_KEYWORDS: Dict[OpportunityCategory, List[str]] = {
    "local SEO": ["local", "search", "seo", "google", "reviews", "near me", "maps"],
    "social media marketing": ["social", "instagram", "facebook", "tiktok", "short-form", "content"],
    "website redesign": ["website", "mobile", "conversion", "booking", "page", "trust"],
    "automation": ["automation", "workflow", "routing", "follow-up", "operations"],
    "AI chatbot": ["ai", "chat", "chatbot", "faq", "assistant"],
    "review management": ["review", "reputation", "rating"],
    "e-commerce": ["ecommerce", "e-commerce", "shopify", "etsy", "store", "commerce"],
    "content creation": ["content", "video", "blog", "creator", "short-form"],
    "other": [],
}


BUSINESS_TYPES: Dict[OpportunityCategory, List[str]] = {
    "local SEO": ["home services", "dental clinics", "fitness studios", "restaurants"],
    "social media marketing": ["beauty studios", "restaurants", "fitness studios", "retail shops"],
    "website redesign": ["professional services", "medical practices", "home services"],
    "automation": ["home services", "clinics", "appointment-based businesses"],
    "AI chatbot": ["clinics", "service businesses", "e-commerce shops"],
    "review management": ["restaurants", "medical practices", "home services"],
    "e-commerce": ["retail shops", "makers", "boutiques"],
    "content creation": ["fitness studios", "restaurants", "beauty studios"],
    "other": ["local service businesses"],
}


def run_market_trends_research(store: SQLiteStore, query: str = "local business marketing trends") -> ResearchRun:
    now = now_iso()
    sources = default_sources()
    trends = fetch_trends_from_sources(sources)
    opportunities = generate_opportunities_from_trends(trends)
    store.save_trends(trends)
    store.save_opportunities(opportunities)
    logs = [
        make_log("Market Trends Agent started research-only scan."),
        make_log(f"Fetched or generated {len(trends)} trend items from safe RSS/fallback sources."),
        make_log(f"Classified {len(opportunities)} market opportunities for Boss Agent review."),
        make_log("No paid APIs, scraping, posting, outreach, or trading executed.", "warning"),
    ]
    return store.save_research_run(
        ResearchRun(
            id=new_id(),
            agentId="market-trends",
            query=query,
            status="completed",
            sources=sources,
            trendItemIds=[trend.id for trend in trends],
            opportunityIds=[opportunity.id for opportunity in opportunities],
            logs=logs,
            createdAt=now,
            updatedAt=now,
        )
    )


def generate_opportunities_from_trends(trends: List[TrendItem]) -> List[MarketOpportunity]:
    opportunities: List[MarketOpportunity] = []
    for trend in trends:
        category = classify_opportunity(trend)
        score = score_opportunity(trend, category)
        difficulty = difficulty_for_category(category)
        risk = "medium" if category in {"automation", "AI chatbot", "e-commerce"} else "low"
        opportunities.append(
            MarketOpportunity(
                id=new_id(),
                trendItemId=trend.id,
                category=category,
                score=score,
                whyItMatters=why_it_matters(category, trend),
                recommendedBusinessTypes=BUSINESS_TYPES[category],
                suggestedMissionTitle=f"Evaluate {category} offer from trend: {trend.title[:58]}",
                suggestedMissionDescription=(
                    f"Research-only mission. Review trend signal from {trend.sourceName}, identify practical local business offers, "
                    "and stop before outreach or external action."
                ),
                practicality=max(45, 95 - difficulty),
                likelyProfit=profit_for_category(category),
                executionDifficulty=difficulty,
                risk=risk,
                createdAt=now_iso(),
            )
        )
    return opportunities


def create_missions_from_opportunities(store: SQLiteStore) -> List[Mission]:
    opportunities = store.list_opportunities()
    worthwhile = []
    seen_titles = set()
    for opportunity in opportunities:
        if opportunity.score < 62 or opportunity.executionDifficulty > 75 or opportunity.risk == "critical":
            continue
        if opportunity.suggestedMissionTitle in seen_titles:
            continue
        seen_titles.add(opportunity.suggestedMissionTitle)
        worthwhile.append(opportunity)
    worthwhile.sort(key=lambda item: (item.score, item.likelyProfit, -item.executionDifficulty), reverse=True)
    missions: List[Mission] = []
    for opportunity in worthwhile[:5]:
        missions.append(
            store.create_mission(
                MissionCreate(
                    title=opportunity.suggestedMissionTitle,
                    description=(
                        f"{opportunity.suggestedMissionDescription} Why it matters: {opportunity.whyItMatters} "
                        "Boss Agent must review before any outreach/contact."
                    ),
                    priority="high" if opportunity.score >= 78 else "medium",
                    assignedAgentId="market-trends",
                    category="local_business",
                    requiresApproval=False,
                )
            )
        )
    return missions


def classify_opportunity(trend: TrendItem) -> OpportunityCategory:
    text = f"{trend.title} {trend.summary}".lower()
    best_category: OpportunityCategory = "other"
    best_hits = 0
    for category, keywords in CATEGORY_KEYWORDS.items():
        hits = sum(1 for keyword in keywords if keyword in text)
        if hits > best_hits:
            best_category = category
            best_hits = hits
    return best_category


def score_opportunity(trend: TrendItem, category: OpportunityCategory) -> int:
    base = 48
    text = f"{trend.title} {trend.summary}".lower()
    base += min(25, sum(6 for keyword in CATEGORY_KEYWORDS[category] if keyword in text))
    if category in {"local SEO", "website redesign", "social media marketing", "automation", "AI chatbot"}:
        base += 14
    if trend.rawCategory == "placeholder":
        base -= 4
    return max(1, min(100, base))


def difficulty_for_category(category: OpportunityCategory) -> int:
    return {
        "local SEO": 42,
        "social media marketing": 38,
        "website redesign": 58,
        "automation": 64,
        "AI chatbot": 68,
        "review management": 35,
        "e-commerce": 62,
        "content creation": 44,
        "other": 55,
    }[category]


def profit_for_category(category: OpportunityCategory) -> int:
    return {
        "local SEO": 78,
        "social media marketing": 70,
        "website redesign": 82,
        "automation": 86,
        "AI chatbot": 84,
        "review management": 68,
        "e-commerce": 72,
        "content creation": 62,
        "other": 50,
    }[category]


def why_it_matters(category: OpportunityCategory, trend: TrendItem) -> str:
    return (
        f"{category} is a practical local-business wedge because this trend suggests demand for clearer acquisition, "
        f"trust, or operational leverage. Signal: {trend.title}"
    )
