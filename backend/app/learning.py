from __future__ import annotations

from collections import Counter, defaultdict

from .models import AgentPerformanceSummary, LearningInsight, ScoringAdjustment
from .storage import SQLiteStore
from .utils import new_id, now_iso


POSITIVE_LEAD_FEEDBACK = {"good_lead", "high_potential", "contact_later"}
NEGATIVE_LEAD_FEEDBACK = {"bad_lead", "low_budget", "bad_fit", "wrong_category", "duplicate", "too_risky", "not_enough_info"}
POSITIVE_AGENT_FEEDBACK = {"excellent", "useful"}
NEGATIVE_AGENT_FEEDBACK = {"not_useful", "wrong", "risky", "low_quality"}
POSITIVE_ROUTE_FEEDBACK = {"good_route"}
NEGATIVE_ROUTE_FEEDBACK = {"bad_route", "too_expensive", "too_weak", "too_slow", "failed"}


def generate_learning_insights(store: SQLiteStore) -> list[LearningInsight]:
    now = now_iso()
    insights: list[LearningInsight] = []
    leads_by_id = {lead.id: lead for lead in store.list_leads()}

    lead_feedback = store.list_lead_feedback()
    positive_city_counts: Counter[str] = Counter()
    negative_city_counts: Counter[str] = Counter()
    category_feedback: Counter[tuple[str, str]] = Counter()
    for feedback in lead_feedback:
        lead = leads_by_id.get(feedback.leadId)
        if lead is None:
            continue
        if feedback.feedbackType in POSITIVE_LEAD_FEEDBACK:
            positive_city_counts[lead.city] += 1
        if feedback.feedbackType in NEGATIVE_LEAD_FEEDBACK:
            negative_city_counts[lead.city] += 1
        category_feedback[(lead.category, feedback.feedbackType)] += 1

    for city, count in positive_city_counts.most_common(3):
        insights.append(_insight(f"{city} lead quality signal", f"{city} leads have {count} positive user feedback marks. Prioritize similar leads when confidence is not weak.", "Local Business", None, city, None, "feedback", 70, 72, "Boost similar city leads modestly and keep verification requirements."))
    for city, count in negative_city_counts.most_common(3):
        insights.append(_insight(f"{city} caution signal", f"{city} leads have {count} negative user feedback marks. Deprioritize unless evidence quality improves.", "Local Business", None, city, None, "feedback", 68, 70, "Reduce priority for similar weak-evidence leads."))
    for (category, feedback_type), count in category_feedback.most_common(5):
        if count >= 1:
            direction = "positive" if feedback_type in POSITIVE_LEAD_FEEDBACK else "negative"
            insights.append(_insight(f"{category} {direction} pattern", f"{category.replace('_', ' ')} leads were marked {feedback_type.replace('_', ' ')} {count} time(s).", "Local Business", None, None, category, "feedback", 62, 64, "Use this pattern in lead ranking until contradicted by stronger outcomes."))

    agent_feedback = store.list_agent_feedback()
    agent_counts: dict[str, Counter[str]] = defaultdict(Counter)
    for feedback in agent_feedback:
        agent_counts[feedback.agentName][feedback.rating] += 1
    for agent, counts in agent_counts.items():
        negative = sum(counts[rating] for rating in NEGATIVE_AGENT_FEEDBACK)
        positive = sum(counts[rating] for rating in POSITIVE_AGENT_FEEDBACK)
        if positive:
            insights.append(_insight(f"{agent} useful output pattern", f"{agent} has {positive} useful/excellent feedback mark(s). Reuse this agent for similar tasks.", None, agent, None, None, "agent_performance", 66, 62, "Keep current routing unless route feedback contradicts it."))
        if negative:
            insights.append(_insight(f"{agent} quality issue", f"{agent} has {negative} negative feedback mark(s). Require stronger evidence or review for similar outputs.", None, agent, None, None, "agent_performance", 70, 74, "Add review pressure and lower confidence for similar recommendations."))

    route_feedback = store.list_route_feedback()
    route_counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
    for feedback in route_feedback:
        route_counts[(feedback.agentName, feedback.selectedProvider)][feedback.rating] += 1
    for (agent, provider), counts in route_counts.items():
        bad = sum(counts[rating] for rating in NEGATIVE_ROUTE_FEEDBACK)
        good = sum(counts[rating] for rating in POSITIVE_ROUTE_FEEDBACK)
        if bad:
            insights.append(_insight(f"{agent} route weakness", f"{provider} has {bad} negative route feedback mark(s) for {agent}.", None, agent, None, None, "route_performance", 72, 76, "Prefer fallback or stronger configured provider for this agent/task type."))
        if good:
            insights.append(_insight(f"{agent} route acceptable", f"{provider} has {good} good route feedback mark(s) for {agent}.", None, agent, None, None, "route_performance", 62, 58, "Keep provider eligible for similar low-risk tasks."))

    if not insights:
        insights.append(_insight("Insufficient feedback", "No strong feedback pattern exists yet. Keep deterministic behavior and avoid overfitting.", None, None, None, None, "feedback", 55, 50, "Collect more lead, mission, agent, and route feedback."))

    return [store.save_learning_insight(insight.model_copy(update={"createdAt": now})) for insight in insights[:16]]


def recalculate_scoring_adjustments(store: SQLiteStore) -> list[ScoringAdjustment]:
    now = now_iso()
    leads_by_id = {lead.id: lead for lead in store.list_leads()}
    city_scores: Counter[str] = Counter()
    category_scores: Counter[str] = Counter()

    for feedback in store.list_lead_feedback():
        lead = leads_by_id.get(feedback.leadId)
        if lead is None:
            continue
        value = 6 if feedback.feedbackType in POSITIVE_LEAD_FEEDBACK else -6 if feedback.feedbackType in NEGATIVE_LEAD_FEEDBACK else 0
        city_scores[lead.city] += value
        category_scores[lead.category] += value

    adjustments: list[ScoringAdjustment] = []
    for city, value in city_scores.items():
        if value:
            adjustments.append(_adjustment("Local Business", city, None, "lead_feedback_city", max(-15, min(15, value)), f"User feedback pattern for {city} leads.", 65, now))
    for category, value in category_scores.items():
        if value:
            adjustments.append(_adjustment("Local Business", None, category, "lead_feedback_category", max(-15, min(15, value)), f"User feedback pattern for {category.replace('_', ' ')} leads.", 65, now))

    if not adjustments:
        adjustments.append(_adjustment("Local Business", None, None, "insufficient_feedback", 0, "No scoring adjustment yet; more feedback required.", 55, now))

    return [store.save_scoring_adjustment(adjustment) for adjustment in adjustments]


def recalculate_agent_performance(store: SQLiteStore) -> list[AgentPerformanceSummary]:
    now = now_iso()
    tasks_by_agent: dict[str, list] = defaultdict(list)
    for task in store.list_agent_tasks():
        tasks_by_agent[task.agentName].append(task)

    feedback_by_agent: dict[str, Counter[str]] = defaultdict(Counter)
    for feedback in store.list_agent_feedback():
        feedback_by_agent[feedback.agentName][feedback.rating] += 1

    profiles = {profile.agentName: profile for profile in store.list_runtime_profiles()}
    agent_names = set(tasks_by_agent) | set(feedback_by_agent) | set(profiles)
    summaries: list[AgentPerformanceSummary] = []
    for agent in sorted(agent_names):
        tasks = tasks_by_agent.get(agent, [])
        feedback_counts = feedback_by_agent.get(agent, Counter())
        useful = sum(feedback_counts[rating] for rating in POSITIVE_AGENT_FEEDBACK)
        negative = sum(feedback_counts[rating] for rating in NEGATIVE_AGENT_FEEDBACK)
        total = len(tasks)
        successful = len([task for task in tasks if task.status == "completed"])
        failed = len([task for task in tasks if task.status == "failed"])
        quality = max(1, min(100, 65 + useful * 8 - negative * 10 + successful * 2 - failed * 8))
        common_issues = []
        if negative:
            common_issues.append("Negative user feedback requires tighter review.")
        if failed:
            common_issues.append("Some assigned tasks failed.")
        strengths = []
        if useful:
            strengths.append("User marked outputs useful.")
        if successful:
            strengths.append("Completes safe local tasks.")
        recommended = ["Keep deterministic fallback until provider quality is proven."]
        if negative:
            recommended.append("Require stronger evidence before Alfonzo promotes this output.")
        summaries.append(AgentPerformanceSummary(id=new_id(), agentName=agent, division=profiles.get(agent).division if profiles.get(agent) else "Unknown", totalTasks=total, successfulTasks=successful, failedTasks=failed, usefulFeedbackCount=useful, negativeFeedbackCount=negative, averageQualityScore=quality, commonIssues=common_issues, strengths=strengths, recommendedChanges=recommended, updatedAt=now))
    return [store.save_agent_performance_summary(summary) for summary in summaries]


def _insight(title: str, insight: str, division: str | None, agent: str | None, city: str | None, category: str | None, source_type: str, confidence: int, impact: int, action: str) -> LearningInsight:
    return LearningInsight(id=new_id(), title=title, insight=insight, relatedDivision=division, relatedAgent=agent, relatedCity=city, relatedCategory=category, sourceType=source_type, confidence=confidence, impactScore=impact, recommendedAction=action, createdAt=now_iso())


def _adjustment(division: str | None, city: str | None, category: str | None, factor: str, value: int, reason: str, confidence: int, now: str) -> ScoringAdjustment:
    return ScoringAdjustment(id=new_id(), division=division, city=city, category=category, factorName=factor, adjustmentValue=value, reason=reason, confidence=confidence, active=True, createdAt=now, updatedAt=now)
