from __future__ import annotations

from .agent_executor import execute_agent
from .ecommerce_scoring import ip_risk_terms, score_product_idea
from .models import (
    ActivityLogEntry,
    AgentExecutionRequest,
    ApprovalGate,
    EcommerceNicheCreate,
    EcommerceNiche,
    EcommerceOpportunityScanRequest,
    EcommerceProductIdea,
    EcommerceProductIdeaCreate,
    EcommerceWorkflowRun,
    IPRiskReview,
    ListingDraft,
    PricingAnalysis,
    ProductConcept,
    ToolExecutionRequest,
)
from .storage import SQLiteStore
from .tools import execute_tool
from .utils import new_id, now_iso


def generate_product_ideas(store: SQLiteStore, request: EcommerceOpportunityScanRequest) -> list[EcommerceProductIdea]:
    _run_safe_tool(store, "product-idea-generator", "E-Commerce Product Trend Scout", "generate_product_ideas", request.goal)
    templates = _idea_templates(request)
    ideas: list[EcommerceProductIdea] = []
    for item in templates[: request.maxIdeas]:
        idea = EcommerceProductIdea(**item)
        score = score_product_idea(idea)
        updated = idea.model_copy(
            update={
                "opportunityScore": score["opportunityScore"],
                "confidenceScore": score["confidenceScore"],
                "difficultyScore": score["difficultyScore"],
                "riskLevel": score["riskLevel"],
            }
        )
        ideas.append(store.save_ecommerce_idea(updated))
    return ideas


def validate_niche(store: SQLiteStore, payload: EcommerceNicheCreate) -> EcommerceNiche:
    _run_safe_tool(store, "ecommerce-research", "Niche Validation Agent", "validate_niche", payload.name)
    return store.create_ecommerce_niche(payload)


def create_product_concept(store: SQLiteStore, idea_id: str) -> ProductConcept:
    idea = _require_idea(store, idea_id)
    _run_safe_tool(store, "product-idea-generator", "Printify Product Concept Agent", "create_product_concept", idea.title)
    now = now_iso()
    concept = ProductConcept(
        id=new_id(),
        productIdeaId=idea.id,
        title=f"{idea.title} concept",
        productType=idea.productType,
        designDirection=f"Clean, niche-specific design for {idea.targetAudience}. Avoid copyrighted names, logos, and recognizable protected characters.",
        mockupDescription=f"Mockup should show {idea.productType} in a realistic lifestyle setting for {idea.niche}.",
        printifyProductSuggestion=_printify_suggestion(idea.productType),
        variations=["minimal text version", "premium gift version", "seasonal colorway"],
        targetAudience=idea.targetAudience,
        valueProposition=idea.problemSolved or f"Specific product angle for {idea.targetAudience}.",
        status="concept",
        createdAt=now,
        updatedAt=now,
    )
    store.update_ecommerce_idea(idea.id, {"status": "draft_ready"})
    return store.save_product_concept(concept)


def draft_listing(store: SQLiteStore, idea_id: str) -> ListingDraft:
    idea = _require_idea(store, idea_id)
    _run_safe_tool(store, "listing-draft", "Etsy Listing Draft Agent", "draft_listing", idea.title)
    now = now_iso()
    platform = _primary_platform(idea)
    tags = _tags_for_idea(idea)
    draft = ListingDraft(
        id=new_id(),
        productIdeaId=idea.id,
        platform=platform,
        title=_listing_title(idea),
        description=(
            f"Draft-only listing for {idea.title}. Built for {idea.targetAudience}. "
            f"Angle: {idea.uniquenessAngle}. This copy must be reviewed before any marketplace publishing."
        ),
        bulletPoints=[
            f"Designed for {idea.targetAudience}",
            idea.problemSolved or "Specific niche use case, not a generic product",
            "Draft copy only; no live listing has been created",
        ],
        tags=tags[:13],
        seoKeywords=tags,
        priceSuggestion=_price_for_type(idea.productType),
        shippingNotes="Estimate only. Confirm production, shipping, returns, and platform fees before publishing.",
        imagePromptIdeas=[
            f"High-quality mockup of {idea.productType} for {idea.niche}",
            "Neutral background product detail shot",
            "Lifestyle scene showing the target customer use case",
        ],
        status="draft",
        approvalRequired=True,
        createdAt=now,
        updatedAt=now,
    )
    store.update_ecommerce_idea(idea.id, {"status": "draft_ready"})
    return store.save_listing_draft(draft)


def create_pricing_analysis(store: SQLiteStore, idea_id: str) -> PricingAnalysis:
    idea = _require_idea(store, idea_id)
    _run_safe_tool(store, "pricing-estimate", "E-Commerce Pricing Agent", "estimate_pricing", idea.title)
    now = now_iso()
    analysis = PricingAnalysis(
        id=new_id(),
        productIdeaId=idea.id,
        platform=_primary_platform(idea),
        estimatedCost="$8-$18" if "printify" in idea.platformTargets else "$3-$12",
        suggestedPrice=_price_for_type(idea.productType),
        estimatedMargin="Target 35%-55% after platform, production, and shipping assumptions.",
        pricingTier="mid",
        assumptions=[
            "No paid supplier API connected.",
            "Fulfillment, ad cost, return rate, and platform fees must be confirmed before launch.",
            "This is a planning estimate, not a live quote.",
        ],
        reasoning="Mid-tier pricing leaves room for discounts while avoiding a commodity race to the bottom.",
        createdAt=now,
        updatedAt=now,
    )
    return store.save_pricing_analysis(analysis)


def run_ip_risk_review(store: SQLiteStore, idea_id: str) -> IPRiskReview:
    idea = _require_idea(store, idea_id)
    _run_safe_tool(store, "ip-trademark-risk", "IP / Trademark Risk Agent", "review_ip_risk", idea.title)
    now = now_iso()
    flagged = ip_risk_terms(" ".join([idea.title, idea.niche, idea.uniquenessAngle, idea.trendSignal]))
    risk = "high" if flagged else ("medium" if idea.competitionLevel == "high" else "low")
    review = IPRiskReview(
        id=new_id(),
        productIdeaId=idea.id,
        riskLevel=risk,
        flaggedTerms=flagged,
        concerns=(
            [f"Potential protected term/theme detected: {term}" for term in flagged]
            if flagged
            else ["No obvious protected brand, celebrity, team, or franchise terms detected by heuristic screen."]
        ),
        recommendation=(
            "Do not publish until a human completes proper trademark/IP review."
            if flagged
            else "Proceed only as a draft. Still avoid copied artwork, protected phrases, team names, celebrities, and platform policy violations."
        ),
        createdAt=now,
        updatedAt=now,
    )
    return store.save_ip_risk_review(review)


def run_ecommerce_opportunity_scan(
    store: SQLiteStore,
    request: EcommerceOpportunityScanRequest,
) -> EcommerceWorkflowRun:
    now = now_iso()
    execute_agent(
        store,
        AgentExecutionRequest(
            agentName="Alfonzo - Boss Agent",
            division="E-Commerce",
            taskType="ecommerce_workflow_planning",
            prompt=f"Create a safe draft-only e-commerce opportunity scan for: {request.goal}",
            riskLevel="medium",
            requiredCapabilities=["planning", "commerce_research"],
        ),
    )
    ideas = generate_product_ideas(store, request)
    selected = sorted(ideas, key=lambda item: item.opportunityScore, reverse=True)[: min(3, len(ideas))]
    approval_gate_ids: list[str] = []
    for idea in selected:
        create_product_concept(store, idea.id)
        draft = draft_listing(store, idea.id)
        create_pricing_analysis(store, idea.id)
        run_ip_risk_review(store, idea.id)
        gate = ApprovalGate(
            id=new_id(),
            missionPlanId="ecommerce",
            approvalType="ecommerce_publish_guardrail",
            reason="Marketplace publishing, product creation, orders, samples, ads, supplier contact, and paid APIs require explicit approval.",
            requestedAction=f"Approval required before any external action for draft listing: {draft.title}.",
            status="pending",
            createdAt=now_iso(),
        )
        store.save_approval_gate(gate)
        approval_gate_ids.append(gate.id)

    execute_agent(
        store,
        AgentExecutionRequest(
            agentName="E-Commerce Critic Agent",
            division="E-Commerce",
            taskType="ecommerce_quality_risk_review",
            prompt=f"Review top draft-only e-commerce ideas for risk and practicality: {[idea.title for idea in selected]}",
            riskLevel="medium",
            requiredCapabilities=["risk_review", "commerce"],
        ),
    )
    summary = (
        f"Generated {len(ideas)} e-commerce idea(s), selected {len(selected)} for concept/listing/pricing/IP draft review. "
        "No live Etsy, Shopify, Printify, supplier, ad, payment, or marketplace action was executed."
    )
    run = EcommerceWorkflowRun(
        id=new_id(),
        goal=request.goal,
        platformFocus=request.platformFocus,
        niche=request.niche,
        status="completed",
        generatedIdeas=[idea.id for idea in ideas],
        selectedIdeas=[idea.id for idea in selected],
        summary=summary,
        approvalGateIds=approval_gate_ids,
        createdAt=now,
        updatedAt=now_iso(),
    )
    store._insert_payload(
        "activity_logs",
        new_id(),
        ActivityLogEntry(id=new_id(), timestamp=now_iso(), message=f"E-Commerce Opportunity Scan completed: {summary}", tone="success").model_dump(),
        now_iso(),
        replace=True,
    )
    return store.save_ecommerce_workflow_run(run)


def _idea_templates(request: EcommerceOpportunityScanRequest) -> list[dict]:
    now = now_iso()
    source_type = request.mode
    niche = request.niche or _niche_from_goal(request.goal)
    platform_targets = _platforms(request.platformFocus)
    base = [
        {
            "title": f"{niche} decision journal printable",
            "niche": niche,
            "productType": "digital printable",
            "platformTargets": ["etsy", "shopify"] if request.platformFocus == "all" else platform_targets,
            "targetAudience": f"Busy buyers in the {niche} niche who want a simple planning aid",
            "trendSignal": "Low-cost digital products remain useful when they solve a specific planning pain.",
            "problemSolved": "Turns vague goals into repeatable checklists and lightweight tracking.",
            "uniquenessAngle": "Positioned around a specific audience and practical outcome instead of generic templates.",
            "estimatedDemand": "medium",
            "competitionLevel": "medium",
            "difficultyScore": 38,
            "opportunityScore": 50,
            "confidenceScore": 58,
            "riskLevel": "low",
            "status": "idea",
            "sourceType": source_type,
            "createdByAgent": "E-Commerce Product Trend Scout",
            "id": new_id(),
            "createdAt": now,
            "updatedAt": now,
        },
        {
            "title": f"{niche} gift mug with original phrase",
            "niche": niche,
            "productType": "print-on-demand mug",
            "platformTargets": ["etsy", "printify"] if request.platformFocus == "all" else platform_targets,
            "targetAudience": f"Gift buyers looking for practical {niche} humor without protected references",
            "trendSignal": "Giftable niche POD products are viable when the angle is specific and original.",
            "problemSolved": "Gives buyers a low-risk gift for a clearly defined recipient.",
            "uniquenessAngle": "Original micro-niche phrase and clean typography, no brand/celebrity borrowing.",
            "estimatedDemand": "medium",
            "competitionLevel": "high",
            "difficultyScore": 48,
            "opportunityScore": 50,
            "confidenceScore": 55,
            "riskLevel": "medium",
            "status": "idea",
            "sourceType": source_type,
            "createdByAgent": "Printify Product Concept Agent",
            "id": new_id(),
            "createdAt": now,
            "updatedAt": now,
        },
        {
            "title": f"{niche} starter kit bundle",
            "niche": niche,
            "productType": "bundle",
            "platformTargets": platform_targets,
            "targetAudience": f"Beginners entering the {niche} space",
            "trendSignal": "Bundles reduce choice overload and can support higher perceived value.",
            "problemSolved": "Packages several small useful assets into one beginner-friendly kit.",
            "uniquenessAngle": "Outcome-focused bundle with checklist, guide, and companion product concept.",
            "estimatedDemand": "high",
            "competitionLevel": "medium",
            "difficultyScore": 56,
            "opportunityScore": 50,
            "confidenceScore": 60,
            "riskLevel": "low",
            "status": "idea",
            "sourceType": source_type,
            "createdByAgent": "Niche Validation Agent",
            "id": new_id(),
            "createdAt": now,
            "updatedAt": now,
        },
        {
            "title": f"{niche} low-maintenance dropshipping accessory",
            "niche": niche,
            "productType": "dropshipping accessory",
            "platformTargets": ["dropshipping", "shopify"] if request.platformFocus == "all" else platform_targets,
            "targetAudience": f"Specific {niche} customers who need a simple accessory replacement",
            "trendSignal": "Accessory research can be useful, but supplier, quality, shipping, and return risk remain unverified.",
            "problemSolved": "Targets a recurring accessory need rather than a fad product.",
            "uniquenessAngle": "Focus on low complexity, clear use case, and no claims requiring substantiation.",
            "estimatedDemand": "unknown",
            "competitionLevel": "medium",
            "difficultyScore": 68,
            "opportunityScore": 50,
            "confidenceScore": 40,
            "riskLevel": "medium",
            "status": "researching",
            "sourceType": source_type,
            "createdByAgent": "AI Dropshipping Research Agent",
            "id": new_id(),
            "createdAt": now,
            "updatedAt": now,
        },
    ]
    return base


def _run_safe_tool(store: SQLiteStore, tool_id: str, agent: str, action: str, preview: str) -> None:
    execute_tool(
        store,
        ToolExecutionRequest(
            toolId=tool_id,
            agentName=agent,
            division="E-Commerce",
            requestedAction=action,
            riskLevel="low",
            inputPreview=preview[:500],
        ),
    )


def _require_idea(store: SQLiteStore, idea_id: str) -> EcommerceProductIdea:
    idea = store.get_ecommerce_idea(idea_id)
    if idea is None:
        raise ValueError("E-Commerce product idea not found")
    return idea


def _platforms(focus: str) -> list[str]:
    if focus == "all":
        return ["etsy", "printify", "shopify"]
    return [focus]


def _primary_platform(idea: EcommerceProductIdea) -> str:
    if not idea.platformTargets:
        return "etsy"
    return "etsy" if "etsy" in idea.platformTargets else idea.platformTargets[0]


def _niche_from_goal(goal: str) -> str:
    text = goal.lower()
    if "pet" in text:
        return "pet owners"
    if "fitness" in text:
        return "home fitness"
    if "teacher" in text or "school" in text:
        return "teachers"
    if "wedding" in text:
        return "wedding planning"
    return "practical niche productivity"


def _tags_for_idea(idea: EcommerceProductIdea) -> list[str]:
    words = [word.strip("-_,.") for word in f"{idea.niche} {idea.productType} {idea.targetAudience}".lower().split()]
    base = [word for word in words if len(word) > 3]
    return list(dict.fromkeys(base + ["gift idea", "custom", "minimal", "practical", "small business"]))


def _listing_title(idea: EcommerceProductIdea) -> str:
    return f"{idea.title} | Original {idea.productType} for {idea.niche}"[:140]


def _price_for_type(product_type: str) -> str:
    text = product_type.lower()
    if "digital" in text or "printable" in text:
        return "$5-$14"
    if "mug" in text:
        return "$18-$28"
    if "bundle" in text:
        return "$19-$49"
    return "$24-$59"


def _printify_suggestion(product_type: str) -> str:
    text = product_type.lower()
    if "mug" in text:
        return "11oz or 15oz ceramic mug, fulfilled only after supplier pricing/quality is reviewed."
    if "shirt" in text or "apparel" in text:
        return "Unisex cotton tee or sweatshirt, draft only until sample/policy review."
    return "Use Printify only if product type maps cleanly to a low-defect, low-return catalog item."
