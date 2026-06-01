import { AlertTriangle, Archive, BadgeDollarSign, FileText, Search, ShieldCheck, Sparkles } from "lucide-react";
import { useState } from "react";
import type {
  ApprovalGate,
  EcommerceFeedbackType,
  EcommercePlatformFocus,
  EcommerceProductIdea,
  EcommerceWorkflowRun,
  IPRiskReview,
  ListingDraft,
  PricingAnalysis,
  ProductConcept,
} from "../../types/mission";
import { formatDateTime } from "../../utils/time";

interface EcommerceDivisionPanelProps {
  ideas: EcommerceProductIdea[];
  nicheCount: number;
  feedbackCount: number;
  concepts: ProductConcept[];
  listingDrafts: ListingDraft[];
  pricingAnalyses: PricingAnalysis[];
  ipRiskReviews: IPRiskReview[];
  approvalGates: ApprovalGate[];
  latestRun?: EcommerceWorkflowRun;
  onRunScan: (input: { goal: string; platformFocus: EcommercePlatformFocus; niche?: string; maxIdeas: number }) => void;
  onCreateConcept: (ideaId: string) => void;
  onDraftListing: (ideaId: string) => void;
  onPricingAnalysis: (ideaId: string) => void;
  onIPRiskReview: (ideaId: string) => void;
  onArchiveIdea: (ideaId: string) => void;
  onFeedback: (ideaId: string, feedbackType: EcommerceFeedbackType) => void;
}

export function EcommerceDivisionPanel({
  ideas,
  nicheCount,
  feedbackCount,
  concepts,
  listingDrafts,
  pricingAnalyses,
  ipRiskReviews,
  approvalGates,
  latestRun,
  onRunScan,
  onCreateConcept,
  onDraftListing,
  onPricingAnalysis,
  onIPRiskReview,
  onArchiveIdea,
  onFeedback,
}: EcommerceDivisionPanelProps) {
  const [goal, setGoal] = useState("Research Etsy and Printify product ideas for practical niche gifts.");
  const [platformFocus, setPlatformFocus] = useState<EcommercePlatformFocus>("all");
  const [niche, setNiche] = useState("");
  const [maxIdeas, setMaxIdeas] = useState(5);

  function submitScan(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    onRunScan({ goal: goal.trim(), platformFocus, niche: niche.trim() || undefined, maxIdeas });
  }

  const approvalCount = approvalGates.filter((gate) => gate.status === "pending" && gate.approvalType.includes("ecommerce")).length;

  return (
    <section className="panel ecommerce-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">Division / Commerce</span>
          <h2>E-Commerce</h2>
        </div>
        <span className="status-pill status-queued">draft mode</span>
      </div>
      <p className="section-purpose">
        E-Commerce is a draft/research division behind Alfonzo Command Center. It can generate product ideas, concepts, listings, pricing estimates, SEO tags, and IP-risk heuristics. Etsy, Shopify, Printify, suppliers, ads, payments, orders, and publishing are not connected.
      </p>

      <div className="command-summary-grid">
        <article className="mini-panel">
          <div className="card-title-row"><h3>Live Integration Status</h3><ShieldCheck size={15} /></div>
          <div className="lead-meta-grid">
            <span>Etsy: not configured</span>
            <span>Printify: not configured</span>
            <span>Shopify: not configured</span>
            <span>Draft mode: available</span>
          </div>
          <p className="warning-line"><AlertTriangle size={13} />Publishing, orders, samples, supplier contact, ads, paid APIs, and store changes require approval and are not implemented.</p>
        </article>

        <article className="mini-panel">
          <div className="card-title-row"><h3>Division-Specific Test Controls</h3><Search size={15} /></div>
          <form className="compact-form" onSubmit={submitScan}>
            <input value={goal} onChange={(event) => setGoal(event.target.value)} placeholder="E-Commerce goal" />
            <input value={niche} onChange={(event) => setNiche(event.target.value)} placeholder="Optional niche" />
            <div className="form-row">
              <select value={platformFocus} onChange={(event) => setPlatformFocus(event.target.value as EcommercePlatformFocus)}>
                <option value="all">All</option>
                <option value="etsy">Etsy</option>
                <option value="printify">Printify</option>
                <option value="shopify">Shopify</option>
                <option value="dropshipping">Dropshipping</option>
              </select>
              <input type="number" min={1} max={12} value={maxIdeas} onChange={(event) => setMaxIdeas(Number(event.target.value))} />
            </div>
            <button className="primary-button" type="submit">Run E-Commerce Opportunity Scan</button>
          </form>
          <p className="meta-line">Recommended entry point remains Alfonzo Command Center for high-level commerce goals.</p>
        </article>
      </div>

      <div className="metrics-strip">
        <span>{ideas.length} ideas</span>
        <span>{nicheCount} niches</span>
        <span>{concepts.length} concepts</span>
        <span>{listingDrafts.length} listing drafts</span>
        <span>{pricingAnalyses.length} pricing analyses</span>
        <span>{ipRiskReviews.length} IP reviews</span>
        <span>{approvalCount} commerce approvals</span>
        <span>{feedbackCount} feedback items</span>
      </div>

      {latestRun && (
        <article className="mini-panel">
          <div className="card-title-row"><h3>Latest Workflow Run</h3><Sparkles size={15} /></div>
          <p>{latestRun.summary}</p>
          <div className="tag-cloud">
            <span>{latestRun.platformFocus}</span>
            <span>{latestRun.status}</span>
            <span>{formatDateTime(latestRun.updatedAt)}</span>
          </div>
        </article>
      )}

      <div className="intelligence-subgrid">
        <section className="mini-panel wide-panel">
          <div className="card-title-row"><h3>Product Ideas</h3><Sparkles size={15} /></div>
          {ideas.length === 0 ? <p className="meta-line">No e-commerce ideas yet.</p> : ideas.slice(0, 8).map((idea) => (
            <article className="compact-record" key={idea.id}>
              <div className="card-title-row">
                <strong>{idea.title}</strong>
                <span className={`status-pill status-${idea.riskLevel === "high" ? "blocked" : "queued"}`}>{idea.riskLevel}</span>
              </div>
              <p>{idea.problemSolved || idea.trendSignal}</p>
              <div className="lead-meta-grid">
                <span>Niche: {idea.niche}</span>
                <span>Platforms: {idea.platformTargets.join(", ") || "draft"}</span>
                <span>Demand: {idea.estimatedDemand}</span>
                <span>Competition: {idea.competitionLevel}</span>
                <span>Opportunity: {idea.opportunityScore}/100</span>
                <span>Confidence: {idea.confidenceScore}/100</span>
                <span>Difficulty: {idea.difficultyScore}/100</span>
                <span>Source: {idea.sourceType.replace(/_/g, " ")}</span>
              </div>
              <div className="button-row">
                <button onClick={() => onCreateConcept(idea.id)} type="button">Create Concept</button>
                <button onClick={() => onDraftListing(idea.id)} type="button">Draft Listing</button>
                <button onClick={() => onPricingAnalysis(idea.id)} type="button">Pricing</button>
                <button onClick={() => onIPRiskReview(idea.id)} type="button">IP Risk</button>
                <button onClick={() => onArchiveIdea(idea.id)} type="button"><Archive size={13} /> Archive</button>
              </div>
              <div className="button-row">
                {(["good_idea", "high_potential", "too_competitive", "too_risky", "low_margin", "draft_weak"] as EcommerceFeedbackType[]).map((type) => (
                  <button key={type} onClick={() => onFeedback(idea.id, type)} type="button">{type.replace(/_/g, " ")}</button>
                ))}
              </div>
            </article>
          ))}
        </section>

        <section className="mini-panel">
          <div className="card-title-row"><h3>Listing Drafts</h3><FileText size={15} /></div>
          {listingDrafts.slice(0, 5).map((draft) => (
            <article className="compact-record" key={draft.id}>
              <strong>{draft.title}</strong>
              <p>{draft.description}</p>
              <div className="tag-cloud">
                <span>{draft.platform}</span>
                <span>{draft.status}</span>
                <span>{draft.priceSuggestion}</span>
                <span>{draft.approvalRequired ? "approval required" : "local draft"}</span>
              </div>
              <p className="meta-line">Tags: {draft.tags.slice(0, 8).join(", ")}</p>
            </article>
          ))}
        </section>

        <section className="mini-panel">
          <div className="card-title-row"><h3>Pricing + IP Review</h3><BadgeDollarSign size={15} /></div>
          {pricingAnalyses.slice(0, 4).map((analysis) => (
            <article className="compact-record" key={analysis.id}>
              <strong>{analysis.platform} estimate</strong>
              <p>{analysis.reasoning}</p>
              <div className="tag-cloud">
                <span>Cost {analysis.estimatedCost}</span>
                <span>Price {analysis.suggestedPrice}</span>
                <span>{analysis.estimatedMargin}</span>
              </div>
            </article>
          ))}
          {ipRiskReviews.slice(0, 4).map((review) => (
            <article className="compact-record" key={review.id}>
              <strong>IP heuristic: {review.riskLevel}</strong>
              <p>{review.recommendation}</p>
              <div className="tag-cloud">
                <span>{review.flaggedTerms.length ? review.flaggedTerms.join(", ") : "no obvious flags"}</span>
                <span>not legal advice</span>
              </div>
            </article>
          ))}
        </section>
      </div>
    </section>
  );
}
