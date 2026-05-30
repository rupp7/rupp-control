from __future__ import annotations

import re
import urllib.error
import urllib.request
from collections import Counter
from typing import Iterable, List

from .market_trends import run_market_trends_research
from .models import (
    BusinessLead,
    BusinessLeadCreate,
    DigitalPresenceAudit,
    FloridaBusinessScanRequest,
    LeadOutcome,
    LeadOutcomeCreate,
    LearningMemory,
    LearningMemoryCreate,
    LocalMarketProfile,
    NoWebsiteOpportunity,
    OutreachDraft,
    WebsiteAudit,
    WebsiteAuditCreate,
    WorkflowRun,
)
from .storage import SQLiteStore
from .utils import make_log, new_id, now_iso


FLORIDA_CITIES = ["Jacksonville", "Tallahassee", "Orlando", "Tampa"]

CATEGORY_FIT = {
    "home_services": 18,
    "medical": 16,
    "professional_services": 16,
    "fitness": 14,
    "beauty": 14,
    "restaurant": 11,
    "retail": 10,
    "other": 8,
}

CITY_FIT = {
    "Jacksonville": 16,
    "Orlando": 16,
    "Tampa": 15,
    "Tallahassee": 12,
}


def score_lead(lead: BusinessLead) -> dict:
    score = 20
    confidence = 45
    difficulty = 40
    weaknesses = set(lead.weaknesses)

    if lead.websiteStatus == "missing":
        score += 24
        confidence += 8
        difficulty -= 8
    elif lead.websiteStatus in {"broken", "unknown"}:
        score += 14
        difficulty += 4
    elif "outdated website" in " ".join(lead.weaknesses).lower() or lead.websiteStatus == "present":
        score += 8

    score += CATEGORY_FIT.get(lead.category, 8)
    score += CITY_FIT.get(lead.city, 8)

    if lead.socialPresenceStatus in {"weak", "missing"}:
        score += 10
    if lead.googleBusinessStatus in {"weak", "missing"}:
        score += 8
    if any("booking" in weakness.lower() or "contact" in weakness.lower() for weakness in weaknesses):
        score += 8
    if lead.suggestedOffer:
        score += 7
        confidence += 8
    if lead.contactEmail or lead.phone:
        confidence += 10
        difficulty -= 5
    if lead.sourceType == "placeholder":
        confidence -= 12
    elif lead.sourceType == "manual":
        confidence += 5
    elif lead.sourceType == "live_researched":
        confidence += 18

    estimated_value = "medium"
    if lead.category in {"medical", "professional_services", "home_services"}:
        estimated_value = "high"
    elif lead.category in {"restaurant", "retail"}:
        estimated_value = "medium"
    if lead.websiteStatus == "unknown" and not lead.contactEmail and not lead.phone:
        estimated_value = "unknown"
        difficulty += 10

    score = clamp(score)
    confidence = clamp(confidence)
    difficulty = clamp(difficulty)
    if score >= 78 and difficulty <= 65:
        recommended_priority = "high"
    elif score >= 55:
        recommended_priority = "medium"
    else:
        recommended_priority = "low"

    return {
        "opportunityScore": score,
        "confidenceScore": confidence,
        "difficultyScore": difficulty,
        "estimatedValue": estimated_value,
        "recommendedPriority": recommended_priority,
    }


def run_digital_presence_audit(store: SQLiteStore, lead_id: str) -> DigitalPresenceAudit:
    lead = require_lead(store, lead_id)
    now = now_iso()
    has_website = "yes" if lead.websiteUrl and lead.websiteStatus != "missing" else "no" if lead.websiteStatus == "missing" else "unknown"
    website_quality = "missing" if lead.websiteStatus == "missing" else "weak" if lead.websiteStatus in {"broken", "unknown"} else "average"
    contact_status = "average" if lead.contactEmail or lead.phone else "weak"
    findings = [
        f"Website status: {lead.websiteStatus}.",
        f"Social presence: {lead.socialPresenceStatus}.",
        f"Google Business presence: {lead.googleBusinessStatus}.",
        "No private/login-required social content inspected.",
    ]
    audit = DigitalPresenceAudit(
        id=new_id(),
        leadId=lead.id,
        hasWebsite=has_website,
        websiteStatus=lead.websiteStatus,
        websiteQuality=website_quality,
        socialPresenceStatus=lead.socialPresenceStatus,
        googleBusinessStatus=lead.googleBusinessStatus,
        contactFunnelStatus=contact_status,
        bookingLeadCaptureStatus="unknown",
        brandConsistencyStatus="unknown" if lead.sourceType == "placeholder" else "average",
        confidenceScore=lead.confidenceScore,
        findings=findings,
        recommendedNextAgent="Website Audit Agent" if has_website == "yes" else "No-Website Opportunity Agent",
        createdAt=now,
        updatedAt=now,
    )
    store.save_digital_presence_audit(audit)
    update_scores(store, lead.id, {"digitalPresenceSummary": " ".join(findings), "assignedAgent": audit.recommendedNextAgent})
    return audit


def audit_website_for_lead(store: SQLiteStore, lead_id: str) -> WebsiteAudit:
    lead = require_lead(store, lead_id)
    if not lead.websiteUrl:
        return failed_website_audit(lead, "No website URL available.")
    audit = audit_website(WebsiteAuditCreate(leadId=lead.id, businessName=lead.businessName, websiteUrl=lead.websiteUrl, city=lead.city))
    store.save_website_audit(audit)
    update_scores(
        store,
        lead.id,
        {
            "websiteStatus": "present" if audit.status == "completed" else "broken",
            "weaknesses": list(dict.fromkeys([*lead.weaknesses, *audit.findings[:4]])),
            "suggestedOffer": audit.suggestedServicePackage,
            "assignedAgent": "Offer Strategy Agent",
        },
    )
    return audit


def audit_website(payload: WebsiteAuditCreate) -> WebsiteAudit:
    now = now_iso()
    try:
        request = urllib.request.Request(payload.websiteUrl, headers={"User-Agent": "MissionControlWebsiteAudit/0.1"})
        with urllib.request.urlopen(request, timeout=5) as response:
            html = response.read(350_000).decode("utf-8", errors="ignore")
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as error:
        return WebsiteAudit(
            **payload.model_dump(),
            id=new_id(),
            status="failed",
            findings=[f"Homepage fetch failed: {error.__class__.__name__}.", "No crawl beyond homepage attempted."],
            overallScore=25,
            opportunityScore=70,
            confidenceScore=35,
            suggestedServicePackage="Starter website or technical recovery audit.",
            recommendedOutreachAngle="Lead with a helpful note that the homepage could not be reviewed reliably.",
            createdAt=now,
            updatedAt=now,
        )

    text = html.lower()
    findings: List[str] = []
    if not re.search(r"<title>[^<]{12,}</title>", html, re.I):
        findings.append("Missing or weak homepage title.")
    if "meta name=\"description\"" not in text:
        findings.append("Missing meta description.")
    if not re.search(r"<h1[\s>]", html, re.I):
        findings.append("No visible H1 detected.")
    if not any(word in text for word in ["contact", "call", "book", "schedule", "quote"]):
        findings.append("Weak call-to-action language.")
    if not re.search(r"tel:|\(\d{3}\)|\d{3}[-.]\d{3}[-.]\d{4}", text):
        findings.append("Phone/contact signal is weak.")
    if not re.search(r"<form|booking|appointment|schedule", text):
        findings.append("Booking or lead-capture form not obvious.")
    if not any(word in text for word in ["review", "testimonial", "licensed", "insured", "years"]):
        findings.append("Trust signals are limited.")
    if any(word in text for word in ["facebook.com", "instagram.com", "tiktok.com", "linkedin.com"]):
        findings.append("Social links detected.")
    if len(html) < 12_000:
        findings.append("Homepage appears thin or underdeveloped.")

    penalty = min(65, len(findings) * 8)
    overall = clamp(88 - penalty)
    opportunity = clamp(100 - overall + 35)
    package = "Website refresh, local SEO basics, and lead capture funnel." if opportunity >= 65 else "Conversion tune-up and local trust improvements."
    return WebsiteAudit(
        **payload.model_dump(),
        id=new_id(),
        status="completed",
        findings=findings or ["Homepage has basic structure; only minor conversion opportunities detected."],
        overallScore=overall,
        opportunityScore=opportunity,
        confidenceScore=72,
        suggestedServicePackage=package,
        recommendedOutreachAngle="Reference a practical improvement opportunity without criticizing the business.",
        createdAt=now,
        updatedAt=now,
    )


def evaluate_no_website(store: SQLiteStore, lead_id: str) -> NoWebsiteOpportunity:
    lead = require_lead(store, lead_id)
    now = now_iso()
    score = 82 if lead.websiteStatus == "missing" else 62
    confidence = 70 if lead.websiteStatus == "missing" else 45
    opportunity = NoWebsiteOpportunity(
        id=new_id(),
        leadId=lead.id,
        businessName=lead.businessName,
        city=lead.city,
        category=lead.category,
        opportunityScore=score,
        confidenceScore=confidence,
        suggestedStarterOffer="Starter website, Google Business optimization, review funnel, and contact form.",
        recommendedOutreachAngle="Lead with visibility and trust: a simple site can help customers understand services and contact faster.",
        reasoning="No verified website creates a clear starter-package opportunity; uncertainty remains until manually verified.",
        createdAt=now,
        updatedAt=now,
    )
    store.save_no_website_opportunity(opportunity)
    update_scores(
        store,
        lead.id,
        {
            "suggestedOffer": opportunity.suggestedStarterOffer,
            "weaknesses": list(dict.fromkeys([*lead.weaknesses, "No verified website"])),
            "assignedAgent": "Offer Strategy Agent",
        },
    )
    return opportunity


def generate_offer(store: SQLiteStore, lead_id: str) -> BusinessLead:
    lead = require_lead(store, lead_id)
    if lead.websiteStatus == "missing":
        offer = "Starter website + Google Business optimization + review funnel."
    elif lead.socialPresenceStatus in {"weak", "missing"}:
        offer = "Website refresh + social content package + lead capture funnel."
    else:
        offer = "Local SEO, conversion tune-up, and monthly maintenance package."
    return update_scores(store, lead.id, {"suggestedOffer": offer, "status": "offer_ready", "assignedAgent": "Offer Strategy Agent"})


def draft_outreach(store: SQLiteStore, lead_id: str) -> BusinessLead:
    lead = require_lead(store, lead_id)
    now = now_iso()
    weakness = lead.weaknesses[0] if lead.weaknesses else "a few digital presence opportunities"
    draft = OutreachDraft(
        id=new_id(),
        leadId=lead.id,
        subject=f"Quick idea for {lead.businessName}",
        body=(
            f"Short email: Hi {lead.businessName} team - I noticed {weakness.lower()}. "
            f"A practical next step could be {lead.suggestedOffer or 'a focused digital presence tune-up'}. "
            "This is only a draft and requires approval before contact.\n\n"
            f"Longer email: I work on practical local-business web, SEO, and lead capture improvements. "
            f"For a {lead.category.replace('_', ' ')} business in {lead.city}, the fastest win may be improving the path from discovery to contact.\n\n"
            "DM version: Quick idea: your digital presence may be able to convert more local demand with a clearer offer and contact path.\n\n"
            "Follow-up angle: share one specific improvement and offer a low-pressure audit."
        ),
        status="awaiting_approval",
        approvalRequirement="approval_required_before_contact",
        createdAt=now,
        updatedAt=now,
    )
    updated = update_scores(
        store,
        lead.id,
        {"outreachDraft": draft.model_dump(), "status": "outreach_drafted", "assignedAgent": "Outreach Draft Agent"},
    )
    return updated


def record_outcome(store: SQLiteStore, lead_id: str, payload: LeadOutcomeCreate) -> LeadOutcome:
    lead = require_lead(store, lead_id)
    outcome = LeadOutcome(id=new_id(), leadId=lead.id, status=payload.status, outcomeType=payload.outcomeType, notes=payload.notes, createdAt=now_iso())
    store.save_lead_outcome(outcome)
    update_scores(store, lead.id, {"status": payload.status})
    memory = LearningMemory(
        id=new_id(),
        memoryType="lead_outcome",
        title=f"{lead.city} {lead.category} outcome: {payload.outcomeType}",
        content=payload.notes or f"Lead {lead.businessName} moved to {payload.status}.",
        relatedCity=lead.city,
        relatedCategory=lead.category,
        relatedAgent="Learning Memory Engine",
        confidence=70,
        impactScore=60,
        createdAt=now_iso(),
        updatedAt=now_iso(),
    )
    store.save_learning_memory(memory)
    return outcome


def generate_market_profiles(store: SQLiteStore) -> List[LocalMarketProfile]:
    leads = store.list_leads()
    profiles: List[LocalMarketProfile] = []
    for city in FLORIDA_CITIES:
        city_leads = [lead for lead in leads if lead.city == city]
        categories = Counter(lead.category for lead in city_leads)
        weaknesses = Counter(weakness for lead in city_leads for weakness in lead.weaknesses)
        profiles.append(
            store.save_market_profile(
                LocalMarketProfile(
                    id=new_id(),
                    city=city,
                    niches=[name for name, _ in categories.most_common(5)] or ["home_services", "medical", "professional_services"],
                    currentTrends=["local SEO", "website redesign", "review management"],
                    promisingCategories=[name for name, _ in categories.most_common(3)] or ["home_services"],
                    avoidedCategories=[],
                    notes=f"Common weakness patterns: {', '.join(name for name, _ in weaknesses.most_common(3)) or 'insufficient lead data yet'}.",
                    updatedAt=now_iso(),
                )
            )
        )
    return profiles


def summarize_lessons(store: SQLiteStore) -> List[LearningMemory]:
    leads = store.list_leads()
    city_counts = Counter(lead.city for lead in leads)
    category_counts = Counter(lead.category for lead in leads)
    weakness_counts = Counter(weakness for lead in leads for weakness in lead.weaknesses)
    now = now_iso()
    memories = [
        LearningMemory(id=new_id(), memoryType="city_pattern", title="Strongest Florida cities", content=str(city_counts.most_common(4)), confidence=65, impactScore=65, createdAt=now, updatedAt=now),
        LearningMemory(id=new_id(), memoryType="category_pattern", title="Strongest categories", content=str(category_counts.most_common(5)), confidence=65, impactScore=70, createdAt=now, updatedAt=now),
        LearningMemory(id=new_id(), memoryType="weakness_pattern", title="Common weakness patterns", content=str(weakness_counts.most_common(6)), confidence=60, impactScore=68, createdAt=now, updatedAt=now),
    ]
    for memory in memories:
        store.save_learning_memory(memory)
    return memories


def run_florida_business_scan(store: SQLiteStore, payload: FloridaBusinessScanRequest) -> WorkflowRun:
    now = now_iso()
    run_market_trends_research(store, f"Florida local business intelligence: {payload.city}")
    cities = FLORIDA_CITIES if payload.city == "all" else [payload.city]
    categories = [payload.category] if payload.category else ["home_services", "medical", "fitness", "professional_services"]
    leads: List[BusinessLead] = []
    for city in cities:
        for category in categories:
            if len(leads) >= payload.maxLeads:
                break
            leads.append(create_florida_lead(store, city, category, payload.mode))
    for lead in leads:
        run_digital_presence_audit(store, lead.id)
        if lead.websiteStatus == "present":
            audit_website_for_lead(store, lead.id)
        else:
            evaluate_no_website(store, lead.id)
        generate_offer(store, lead.id)
        draft_outreach(store, lead.id)
    summarize_lessons(store)
    logs = [
        make_log("Boss Agent received Florida Business Intelligence goal."),
        make_log("Market Trends Agent identified Florida-relevant opportunity categories."),
        make_log(f"Florida Local Business Scout created {len(leads)} research-only lead candidates."),
        make_log("Digital Presence Detective reviewed website/social/Google/contact status."),
        make_log("Website Audit Agent or No-Website Opportunity Agent evaluated each lead."),
        make_log("Offer Strategy Agent generated draft service offers."),
        make_log("Outreach Draft Agent created draft-only outreach requiring approval.", "warning"),
        make_log("Mail Agent remains disabled for sending.", "warning"),
        make_log("Learning Memory Engine stored pattern summaries."),
    ]
    return store.save_workflow_run(
        WorkflowRun(
            id=new_id(),
            workflowName="Florida Business Intelligence Scan",
            status="completed",
            createdAt=now,
            updatedAt=now,
            logs=logs,
            createdLeadIds=[lead.id for lead in leads],
        )
    )


def create_florida_lead(store: SQLiteStore, city: str, category: str, source_type: str) -> BusinessLead:
    templates = {
        "home_services": ("Coastal Home Services", "missing", "weak", "weak", ["No verified website", "Weak local SEO footprint", "No obvious booking funnel"], "Starter website + local SEO + quote form."),
        "medical": ("Neighborhood Wellness Clinic", "present", "weak", "average", ["Weak service clarity", "Booking path needs review", "Trust signals could be stronger"], "Website refresh + booking CTA + review funnel."),
        "fitness": ("Metro Training Studio", "present", "weak", "weak", ["Inconsistent social presence", "Weak intro offer", "Lead capture is unclear"], "Landing page + social content package + intro offer funnel."),
        "professional_services": ("BrightPath Advisory", "unknown", "missing", "unknown", ["Website presence not verified", "Brand consistency unknown", "Contact funnel unclear"], "Digital presence audit + starter landing page."),
    }
    name, website_status, social_status, google_status, weaknesses, offer = templates.get(category, templates["home_services"])
    model_category = category if category in templates else "other"
    score_source = "placeholder" if source_type == "placeholder" else source_type
    lead = store.create_lead(
        BusinessLeadCreate(
            businessName=f"{city} {name}",
            category=model_category,
            city=city,
            state="FL",
            locationLabel=f"{city}, FL",
            location=f"{city}, FL",
            websiteUrl=f"https://example.com/{city.lower()}-{category.replace('_', '-')}" if website_status == "present" else None,
            websiteStatus=website_status,
            socialUrls=[],
            socialPresenceStatus=social_status,
            googleBusinessStatus=google_status,
            contactEmail=None,
            phone=None,
            source="placeholder" if score_source == "placeholder" else "manual",
            sourceType=score_source,
            weaknesses=weaknesses,
            suggestedOffer=offer,
            assignedAgent="Florida Local Business Scout",
            approvalRequirement="approval_required_before_contact",
        )
    )
    return update_scores(store, lead.id, {"assignedAgent": "Digital Presence Detective"})


def update_scores(store: SQLiteStore, lead_id: str, patch: dict) -> BusinessLead:
    current = require_lead(store, lead_id)
    data = current.model_dump()
    data.update(patch)
    scored = score_lead(BusinessLead(**data))
    base_score = scored["opportunityScore"]
    applied_adjustments = []
    for adjustment in store.list_scoring_adjustments():
        if not adjustment.active:
            continue
        if adjustment.division and adjustment.division != "Local Business":
            continue
        if adjustment.city and adjustment.city != data.get("city"):
            continue
        if adjustment.category and adjustment.category != data.get("category"):
            continue
        base_score += adjustment.adjustmentValue
        applied_adjustments.append(f"{adjustment.factorName}: {adjustment.adjustmentValue:+d} ({adjustment.reason})")
    if applied_adjustments:
        scored["opportunityScore"] = clamp(base_score)
        summary = data.get("digitalPresenceSummary") or ""
        data["digitalPresenceSummary"] = f"{summary} Scoring adjustments applied: {'; '.join(applied_adjustments)}".strip()
    data.update(scored)
    updated = store.update_lead(lead_id, data)
    if updated is None:
        raise ValueError(f"Lead not found: {lead_id}")
    return updated


def failed_website_audit(lead: BusinessLead, reason: str) -> WebsiteAudit:
    now = now_iso()
    return WebsiteAudit(
        id=new_id(),
        leadId=lead.id,
        businessName=lead.businessName,
        websiteUrl=lead.websiteUrl or "",
        city=lead.city,
        status="failed",
        findings=[reason],
        overallScore=20,
        opportunityScore=70,
        confidenceScore=35,
        suggestedServicePackage="Starter website or website recovery package.",
        recommendedOutreachAngle="Mention that the website could not be verified and ask for permission to share a quick visibility idea.",
        createdAt=now,
        updatedAt=now,
    )


def require_lead(store: SQLiteStore, lead_id: str) -> BusinessLead:
    lead = store.get_lead(lead_id)
    if lead is None:
        raise ValueError(f"Lead not found: {lead_id}")
    return lead


def clamp(value: int) -> int:
    return max(1, min(100, value))
