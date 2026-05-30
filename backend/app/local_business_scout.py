from __future__ import annotations

from .models import BusinessLeadCreate, LeadResearchTask, LeadResearchTaskCreate
from .storage import SQLiteStore
from .utils import make_log, new_id, now_iso


def run_local_business_scout(store: SQLiteStore, payload: LeadResearchTaskCreate) -> LeadResearchTask:
    now = now_iso()
    source = payload.sourceMode
    leads = [
        store.create_lead(
            BusinessLeadCreate(
                businessName=f"{payload.location} {payload.niche.title()} Studio",
                category="professional_services" if payload.niche == "services" else "other",
                location=payload.location,
                websiteUrl="https://example.com/local-business-placeholder",
                socialUrls=[],
                contactEmail=None,
                phone=None,
                source=source,
                weaknesses=["Needs verification", "Website/social audit not implemented yet", "Outreach not approved"],
                suggestedOffer="Research-only placeholder: audit website, social presence, and local SEO before drafting outreach.",
                opportunityScore=3,
                assignedAgent="Local Business Scout",
            )
        ),
        store.create_lead(
            BusinessLeadCreate(
                businessName=f"North {payload.location} Local Services",
                category="home_services",
                location=payload.location,
                websiteUrl="https://example.com/north-local-services",
                socialUrls=[],
                contactEmail=None,
                phone=None,
                source=source,
                weaknesses=["No live lookup performed", "Lead requires manual validation", "No contact action allowed"],
                suggestedOffer="Local SEO and lead capture funnel after manual validation.",
                opportunityScore=4,
                assignedAgent="Local Business Scout",
            )
        ),
    ]
    logs = [
        make_log(f"Local Business Scout created lead research task for niche '{payload.niche}' in {payload.location}."),
        make_log(f"Lead source mode: {source}. No outreach, scraping, or paid lookup was performed.", "warning"),
        make_log("Web Audit Agent and Social Media Audit Agent remain queued/planned until real analysis is implemented."),
        make_log("Approval required before contacting any business through Mail Agent.", "warning"),
    ]
    return store.save_lead_research_task(
        LeadResearchTask(
            id=new_id(),
            niche=payload.niche,
            location=payload.location,
            sourceMode=source,
            status="completed",
            assignedAgent="Local Business Scout",
            createdLeadIds=[lead.id for lead in leads],
            logs=logs,
            createdAt=now,
            updatedAt=now,
        )
    )
