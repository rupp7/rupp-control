import { MailPlus, Radar } from "lucide-react";
import type { BusinessLead } from "../../types/mission";
import { formatDateTime } from "../../utils/time";

interface BusinessOpportunitiesPanelProps {
  leads: BusinessLead[];
  onCreateScannerMission: () => void;
  onTriggerBackendScan: () => void;
  onCreateOutreachDraft: (leadId: string) => void;
}

export function BusinessOpportunitiesPanel({
  leads,
  onCreateScannerMission,
  onTriggerBackendScan,
  onCreateOutreachDraft,
}: BusinessOpportunitiesPanelProps) {
  return (
    <section className="panel business-panel">
      <div className="section-heading business-heading">
        <div>
          <span className="eyebrow">Workflow</span>
          <h2>Local Business Opportunity Scanner</h2>
        </div>
        <div className="business-actions">
          <button className="primary-button" onClick={onCreateScannerMission} type="button">
            <Radar size={15} />
            Local Sample Scan
          </button>
          <button className="secondary-button" onClick={onTriggerBackendScan} type="button">
            <Radar size={15} />
            Backend Placeholder Scan
          </button>
        </div>
      </div>
      <p className="business-guardrail">
        Emails and messages can be drafted locally, but Mail Agent cannot send anything without explicit approval.
      </p>
      <div className="lead-list">
        {leads.length === 0 ? (
          <div className="empty-state">No business leads yet. Create a sample scanning mission to stage local leads.</div>
        ) : (
          leads.map((lead) => (
            <article className="lead-card" key={lead.id}>
              <div className="card-title-row">
                <div>
                  <h3>{lead.businessName}</h3>
                  <span className="meta-line">
                    {lead.category.replace("_", " ")} / {lead.location}
                  </span>
                </div>
                <span className="lead-score">{lead.opportunityScore}/5</span>
              </div>
              <div className="lead-section">
                <span className="eyebrow">Weaknesses</span>
                <p>{lead.weaknesses.join("; ")}</p>
              </div>
              <div className="lead-section">
                <span className="eyebrow">Suggested offer</span>
                <p>{lead.suggestedOffer}</p>
              </div>
              <div className="lead-meta-grid">
                <span>Status: {lead.status.replace("_", " ")}</span>
                <span>Outreach: {lead.outreachDraft ? lead.outreachDraft.status : "not drafted"}</span>
                <span>Approval: {lead.approvalRequirement.replace(/_/g, " ")}</span>
                <span>Updated: {formatDateTime(lead.updatedAt)}</span>
              </div>
              {lead.outreachDraft && (
                <div className="outreach-preview">
                  <strong>{lead.outreachDraft.subject}</strong>
                  <p>{lead.outreachDraft.body}</p>
                </div>
              )}
              <button
                className="secondary-button"
                disabled={Boolean(lead.outreachDraft)}
                onClick={() => onCreateOutreachDraft(lead.id)}
                type="button"
              >
                <MailPlus size={15} />
                Draft Outreach
              </button>
            </article>
          ))
        )}
      </div>
    </section>
  );
}
