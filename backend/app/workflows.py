from __future__ import annotations

from typing import List

from .local_business_scout import run_local_business_scout
from .market_trends import run_market_trends_research
from .models import ActivityLogEntry, BusinessLead, BusinessLeadCreate, LeadResearchTaskCreate, WorkflowRun
from .storage import SQLiteStore
from .utils import make_log, new_id, now_iso


def _log(message: str, tone: str = "info") -> ActivityLogEntry:
    return make_log(message, tone)


def run_local_business_scan(store: SQLiteStore) -> WorkflowRun:
    now = now_iso()
    research_run = run_market_trends_research(store, "local business opportunity scanner")
    scout_task = run_local_business_scout(
        store,
        LeadResearchTaskCreate(niche="web services and social media marketing", location="local market", sourceMode="placeholder"),
    )
    lead_inputs: List[BusinessLeadCreate] = [
        BusinessLeadCreate(
            businessName="Cedar Street Yoga",
            category="fitness",
            location="Burlington, VT",
            websiteUrl="https://example.com/cedar-street-yoga",
            socialUrls=["https://instagram.com/cedarstreetyoga"],
            contactEmail="studio@cedaryoga.example",
            phone="(802) 555-0119",
            source="placeholder",
            weaknesses=["Inconsistent posting", "No beginner intro funnel", "Weak schedule CTA"],
            suggestedOffer="Social content calendar plus intro class landing page.",
            opportunityScore=4,
            assignedAgent="Local Business Scout",
        ),
        BusinessLeadCreate(
            businessName="Summit Lawn & Snow",
            category="home_services",
            location="Madison, WI",
            websiteUrl="https://example.com/summit-lawn-snow",
            socialUrls=["https://facebook.com/summitlawn"],
            contactEmail="jobs@summitlawn.example",
            phone="(608) 555-0177",
            source="placeholder",
            weaknesses=["Outdated website", "No quote form", "No local SEO service pages"],
            suggestedOffer="Website refresh with quote capture and local SEO pages.",
            opportunityScore=5,
            assignedAgent="Web Audit Agent",
        ),
        BusinessLeadCreate(
            businessName="Marigold Beauty Bar",
            category="beauty",
            location="Savannah, GA",
            websiteUrl="https://example.com/marigold-beauty",
            socialUrls=["https://instagram.com/marigoldbeautybar"],
            contactEmail="hello@marigold.example",
            phone="(912) 555-0126",
            source="placeholder",
            weaknesses=["Good visuals but weak offer structure", "No booking follow-up", "Few review prompts"],
            suggestedOffer="Booking funnel, review request automation, and promo content package.",
            opportunityScore=4,
            assignedAgent="Offer Strategy Agent",
        ),
    ]
    leads = [store.create_lead(lead_input) for lead_input in lead_inputs]
    logs = [
        _log("Boss Agent received goal: find local businesses that could use social media marketing or web services."),
        _log("Market Trends Agent identified opportunity categories for Boss Agent review."),
        _log("Boss Agent created suggested missions only for practical, research-safe opportunities."),
        _log("Local Business Scout created lead research tasks."),
        _log("Web Audit Agent remains queued/planned until real website analysis is implemented."),
        _log("Social Media Audit Agent remains queued/planned until real social analysis is implemented."),
        _log("Offer Strategy Agent queued to convert weaknesses into service offers."),
        _log("Outreach Agent draft queued. Drafting only; no sends are allowed.", "warning"),
        _log("Approval required before contacting businesses through Mail Agent.", "warning"),
    ]
    logs.extend([_log(f"Market Trends research run: {research_run.id}")])
    logs.extend([_log(f"Local Business Scout task: {scout_task.id}")])
    return store.save_workflow_run(
        WorkflowRun(
            id=new_id(),
            workflowName="Local Business Opportunity Scanner",
            status="completed",
            createdAt=now,
            updatedAt=now,
            logs=logs,
            createdLeadIds=[lead.id for lead in leads] + scout_task.createdLeadIds,
        )
    )
