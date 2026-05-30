import { Archive, FileSearch, MailPlus, Radar, SearchCheck, Sparkles } from "lucide-react";
import { useMemo, useState } from "react";
import type { BusinessLead, LeadFeedbackType, LearningMemory, ScoringAdjustment, WebsiteAudit } from "../../types/mission";
import { formatDateTime } from "../../utils/time";

type FloridaCityFilter = "all" | "Jacksonville" | "Tallahassee" | "Orlando" | "Tampa";
type LeadFilter =
  | "all"
  | "website_missing"
  | "website_weak"
  | "social_weak"
  | "high_score"
  | "needs_approval"
  | "draft_ready";

interface BusinessOpportunitiesPanelProps {
  leads: BusinessLead[];
  websiteAudits: WebsiteAudit[];
  learningMemory: LearningMemory[];
  scoringAdjustments: ScoringAdjustment[];
  onCreateScannerMission: () => void;
  onTriggerBackendScan: () => void;
  onRunFloridaScan: (city: FloridaCityFilter) => void;
  onCreateOutreachDraft: (leadId: string) => void;
  onDigitalPresenceAudit: (leadId: string) => void;
  onWebsiteAudit: (leadId: string) => void;
  onNoWebsiteOpportunity: (leadId: string) => void;
  onGenerateOffer: (leadId: string) => void;
  onRecordOutcome: (leadId: string, outcomeType: "approved" | "rejected" | "archived") => void;
  onSummarizeLearning: () => void;
  onLeadFeedback: (leadId: string, feedbackType: LeadFeedbackType) => void;
}

export function BusinessOpportunitiesPanel({
  leads,
  websiteAudits,
  learningMemory,
  scoringAdjustments,
  onCreateScannerMission,
  onTriggerBackendScan,
  onRunFloridaScan,
  onCreateOutreachDraft,
  onDigitalPresenceAudit,
  onWebsiteAudit,
  onNoWebsiteOpportunity,
  onGenerateOffer,
  onRecordOutcome,
  onSummarizeLearning,
  onLeadFeedback,
}: BusinessOpportunitiesPanelProps) {
  const [cityFilter, setCityFilter] = useState<FloridaCityFilter>("all");
  const [leadFilter, setLeadFilter] = useState<LeadFilter>("all");

  const filteredLeads = useMemo(() => {
    return leads.filter((lead) => {
      const leadCity = lead.city ?? lead.location?.split(",")[0];
      if (cityFilter !== "all" && leadCity !== cityFilter) return false;
      if (leadFilter === "website_missing") return lead.websiteStatus === "missing";
      if (leadFilter === "website_weak") return lead.websiteStatus === "broken" || lead.websiteStatus === "unknown";
      if (leadFilter === "social_weak") return lead.socialPresenceStatus === "weak" || lead.socialPresenceStatus === "missing";
      if (leadFilter === "high_score") return (lead.opportunityScore ?? 0) >= 75;
      if (leadFilter === "needs_approval") return lead.approvalRequirement === "approval_required_before_contact";
      if (leadFilter === "draft_ready") return Boolean(lead.outreachDraft);
      return true;
    });
  }, [cityFilter, leadFilter, leads]);

  const bestLeads = [...filteredLeads]
    .sort((a, b) => (b.opportunityScore ?? 0) - (a.opportunityScore ?? 0))
    .slice(0, 3);

  function sourceLabel(lead: BusinessLead): string {
    const source = lead.sourceType ?? lead.source;
    if (source === "sample" || source === "placeholder") return "placeholder";
    if (source === "live_researched") return "live researched";
    return source.replace("_", " ");
  }

  function matchingAdjustments(lead: BusinessLead): ScoringAdjustment[] {
    return scoringAdjustments.filter((adjustment) =>
      adjustment.active &&
      (!adjustment.city || adjustment.city === lead.city) &&
      (!adjustment.category || adjustment.category === lead.category) &&
      (!adjustment.division || adjustment.division === "Local Business")
    );
  }

  return (
    <section className="panel business-panel">
      <div className="section-heading business-heading">
        <div>
          <span className="eyebrow">Research / Florida</span>
          <h2>Florida Business Intelligence</h2>
        </div>
        <div className="business-actions">
          <button className="primary-button" onClick={() => onRunFloridaScan(cityFilter)} type="button">
            <Radar size={15} />
            Florida Scan
          </button>
          <button className="secondary-button" onClick={onCreateScannerMission} type="button">
            <Radar size={15} />
            Local Sample
          </button>
          <button className="secondary-button" onClick={onTriggerBackendScan} type="button">
            <Radar size={15} />
            Backend Placeholder
          </button>
        </div>
      </div>
      <p className="business-guardrail">
        Florida intelligence is research, scoring, learning, and drafting only. Emails/messages cannot be sent without explicit approval.
      </p>
      <div className="filter-row">
        <select value={cityFilter} onChange={(event) => setCityFilter(event.target.value as FloridaCityFilter)}>
          <option value="all">All Florida Targets</option>
          <option value="Jacksonville">Jacksonville</option>
          <option value="Tallahassee">Tallahassee</option>
          <option value="Orlando">Orlando</option>
          <option value="Tampa">Tampa</option>
        </select>
        <select value={leadFilter} onChange={(event) => setLeadFilter(event.target.value as LeadFilter)}>
          <option value="all">All leads</option>
          <option value="website_missing">Website missing</option>
          <option value="website_weak">Website weak</option>
          <option value="social_weak">Social weak/missing</option>
          <option value="high_score">High opportunity score</option>
          <option value="needs_approval">Needs outreach approval</option>
          <option value="draft_ready">Draft ready</option>
        </select>
      </div>

      <div className="boss-review">
        <span className="eyebrow">Boss Agent Review</span>
        {bestLeads.length === 0 ? (
          <p>No reviewed Florida leads yet. Run a Florida scan to generate research-only candidates.</p>
        ) : (
          bestLeads.map((lead) => (
            <p key={lead.id}>
              <strong>{lead.businessName}</strong> is worth review because score {lead.opportunityScore}/100,
              confidence {lead.confidenceScore ?? "unknown"}, difficulty {lead.difficultyScore ?? "unknown"}.
              Next action: {lead.outreachDraft ? "approval required before contact" : "audit/generate offer before outreach"}.
            </p>
          ))
        )}
      </div>

      <div className="lead-list">
        {filteredLeads.length === 0 ? (
          <div className="empty-state">No matching leads. Run Florida scan or adjust filters.</div>
        ) : (
          filteredLeads.map((lead) => (
            <article className="lead-card" key={lead.id}>
              <div className="card-title-row">
                <div>
                  <h3>{lead.businessName}</h3>
                  <span className="meta-line">
                    {(lead.city ?? lead.location ?? "Unknown")}, {lead.state ?? "FL"} / {lead.category.replace("_", " ")}
                  </span>
                </div>
                <span className="lead-score">{lead.opportunityScore ?? 0}</span>
              </div>
              <div className="lead-meta-grid">
                <span>Base: local scoring</span>
                <span>Adjustment: {matchingAdjustments(lead).reduce((total, adjustment) => total + adjustment.adjustmentValue, 0)}</span>
                <span>Website: {lead.websiteStatus ?? "unknown"}</span>
                <span>Social: {lead.socialPresenceStatus ?? "unknown"}</span>
                <span>Confidence: {lead.confidenceScore ?? "unknown"}</span>
                <span>Difficulty: {lead.difficultyScore ?? "unknown"}</span>
                <span>Value: {lead.estimatedValue ?? "unknown"}</span>
                <span>Source: {sourceLabel(lead)}</span>
                <span>Status: {lead.status.replace("_", " ")}</span>
                <span>Approval: {lead.approvalRequirement.replace(/_/g, " ")}</span>
              </div>
              <div className="lead-section">
                <span className="eyebrow">Weaknesses</span>
                <p>{lead.weaknesses.length ? lead.weaknesses.join("; ") : "No weaknesses recorded yet."}</p>
              </div>
              <div className="lead-section">
                <span className="eyebrow">Suggested offer</span>
                <p>{lead.suggestedOffer || "Offer not generated yet."}</p>
              </div>
              <div className="lead-section">
                <span className="eyebrow">Next recommended action</span>
                <p>{lead.outreachDraft ? "Review draft and require approval before contact." : "Audit, generate offer, then draft outreach."}</p>
              </div>
              {matchingAdjustments(lead).length > 0 && (
                <div className="lead-section">
                  <span className="eyebrow">Score influence</span>
                  <p>{matchingAdjustments(lead).map((adjustment) => `${adjustment.factorName} ${adjustment.adjustmentValue > 0 ? "+" : ""}${adjustment.adjustmentValue}: ${adjustment.reason}`).join("; ")}</p>
                </div>
              )}
              <div className="lead-action-grid">
                <button onClick={() => onDigitalPresenceAudit(lead.id)} type="button"><SearchCheck size={14} />Presence</button>
                <button disabled={!lead.websiteUrl} onClick={() => onWebsiteAudit(lead.id)} type="button"><FileSearch size={14} />Website</button>
                <button onClick={() => onNoWebsiteOpportunity(lead.id)} type="button"><Sparkles size={14} />No-Website</button>
                <button onClick={() => onGenerateOffer(lead.id)} type="button"><Sparkles size={14} />Offer</button>
                <button disabled={Boolean(lead.outreachDraft)} onClick={() => onCreateOutreachDraft(lead.id)} type="button"><MailPlus size={14} />Draft</button>
                <button onClick={() => onRecordOutcome(lead.id, "approved")} type="button">Approve</button>
                <button onClick={() => onRecordOutcome(lead.id, "rejected")} type="button">Reject</button>
                <button onClick={() => onRecordOutcome(lead.id, "archived")} type="button"><Archive size={14} />Archive</button>
              </div>
              <div className="feedback-row">
                {[
                  ["good_lead", "Good Lead"],
                  ["bad_lead", "Bad Lead"],
                  ["contact_later", "Contact Later"],
                  ["high_potential", "High Potential"],
                  ["low_budget", "Low Budget"],
                  ["bad_fit", "Bad Fit"],
                  ["wrong_category", "Wrong Category"],
                  ["duplicate", "Duplicate"],
                  ["too_risky", "Too Risky"],
                  ["not_enough_info", "Not Enough Info"],
                ].map(([value, label]) => (
                  <button key={value} onClick={() => onLeadFeedback(lead.id, value as LeadFeedbackType)} type="button">{label}</button>
                ))}
              </div>
              <span className="meta-line">Updated: {formatDateTime(lead.updatedAt)}</span>
            </article>
          ))
        )}
      </div>

      <div className="intelligence-subgrid">
        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Website Audits</h3>
            <span className="eyebrow">{websiteAudits.length} records</span>
          </div>
          {websiteAudits.slice(0, 4).map((audit) => (
            <article className="compact-record" key={audit.id}>
              <strong>{audit.businessName ?? audit.websiteUrl}</strong>
              <p>{audit.status}: score {audit.overallScore}, opportunity {audit.opportunityScore}. {audit.suggestedServicePackage}</p>
            </article>
          ))}
        </section>
        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Learning Memory</h3>
            <button className="secondary-button" onClick={onSummarizeLearning} type="button">Summarize</button>
          </div>
          {learningMemory.slice(0, 5).map((memory) => (
            <article className="compact-record" key={memory.id}>
              <strong>{memory.title}</strong>
              <p>{memory.content}</p>
            </article>
          ))}
        </section>
      </div>
    </section>
  );
}
