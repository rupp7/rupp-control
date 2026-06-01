from __future__ import annotations

from typing import Any, Dict

from .models import EcommerceProductIdea, RiskLevel


HIGH_RISK_TERMS = {
    "disney",
    "marvel",
    "pokemon",
    "nfl",
    "nba",
    "barbie",
    "star wars",
    "taylor swift",
    "harry potter",
    "university",
    "college team",
}


def score_product_idea(idea: EcommerceProductIdea) -> Dict[str, Any]:
    demand = {"high": 24, "medium": 16, "low": 8, "unknown": 10}.get(idea.estimatedDemand, 10)
    competition_penalty = {"low": 0, "medium": 8, "high": 18, "unknown": 10}.get(idea.competitionLevel, 10)
    platform_fit = min(18, len(idea.platformTargets) * 5 + (4 if "printify" in idea.platformTargets else 0))
    audience_fit = 12 if len(idea.targetAudience) > 12 else 5
    uniqueness = 14 if len(idea.uniquenessAngle) > 18 else 6
    problem = 12 if len(idea.problemSolved) > 18 else 5
    ip_penalty = 18 if _contains_risky_term(idea.title + " " + idea.niche + " " + idea.uniquenessAngle) else 0
    difficulty_penalty = max(0, int((idea.difficultyScore - 50) / 3))

    raw_score = 30 + demand + platform_fit + audience_fit + uniqueness + problem - competition_penalty - ip_penalty - difficulty_penalty
    opportunity_score = max(1, min(100, raw_score))
    confidence_score = max(20, min(92, idea.confidenceScore + (8 if idea.sourceType in {"researched", "model_generated"} else 0)))
    difficulty_score = max(1, min(100, idea.difficultyScore + (8 if idea.competitionLevel == "high" else 0)))
    risk_level: RiskLevel = "low"
    if ip_penalty >= 18:
        risk_level = "high"
    elif idea.competitionLevel == "high" or opportunity_score < 45:
        risk_level = "medium"

    recommended_priority = "high" if opportunity_score >= 75 and risk_level in {"low", "medium"} else "medium"
    if opportunity_score < 45 or risk_level == "high":
        recommended_priority = "low"

    return {
        "opportunityScore": opportunity_score,
        "confidenceScore": confidence_score,
        "difficultyScore": difficulty_score,
        "riskLevel": risk_level,
        "recommendedPriority": recommended_priority,
        "reasoning": [
            f"Demand signal contributes {demand} points.",
            f"Competition penalty is {competition_penalty} points.",
            f"Platform fit contributes {platform_fit} points.",
            "IP/trademark heuristic penalty applied." if ip_penalty else "No obvious IP/trademark heuristic flags found.",
        ],
        "scoreBreakdown": {
            "demand": demand,
            "competitionPenalty": competition_penalty,
            "platformFit": platform_fit,
            "audienceFit": audience_fit,
            "uniqueness": uniqueness,
            "problemSolved": problem,
            "ipPenalty": ip_penalty,
            "difficultyPenalty": difficulty_penalty,
        },
    }


def ip_risk_terms(text: str) -> list[str]:
    normalized = text.lower()
    return sorted(term for term in HIGH_RISK_TERMS if term in normalized)


def _contains_risky_term(text: str) -> bool:
    return bool(ip_risk_terms(text))
