import { CheckCircle2, ShieldAlert, XCircle } from "lucide-react";
import { useMemo, useState } from "react";
import type { ApprovalGate } from "../../types/mission";

interface ApprovalConsoleProps {
  approvals: ApprovalGate[];
  onApprove: (gateId: string) => void;
  onReject: (gateId: string) => void;
  onRefresh: () => void;
}

export function ApprovalConsole({ approvals, onApprove, onReject, onRefresh }: ApprovalConsoleProps) {
  const [riskFilter, setRiskFilter] = useState("all");
  const [divisionFilter, setDivisionFilter] = useState("all");
  const divisions = useMemo(() => Array.from(new Set(approvals.map((gate) => gate.division ?? "Command"))), [approvals]);
  const filtered = approvals.filter((gate) => {
    const riskOk = riskFilter === "all" || gate.riskLevel === riskFilter;
    const divisionOk = divisionFilter === "all" || (gate.division ?? "Command") === divisionFilter;
    return riskOk && divisionOk;
  });
  const pending = filtered.filter((gate) => gate.status === "pending");
  const history = filtered.filter((gate) => gate.status !== "pending");

  return (
    <section className="panel-card wide-panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">Approval Console</span>
          <h2>External, Paid, Destructive, and High-Risk Gates</h2>
        </div>
        <button className="secondary-button" onClick={onRefresh} type="button">Refresh</button>
      </div>

      <div className="button-row">
        <select value={riskFilter} onChange={(event) => setRiskFilter(event.target.value)}>
          <option value="all">All risk</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="critical">Critical</option>
        </select>
        <select value={divisionFilter} onChange={(event) => setDivisionFilter(event.target.value)}>
          <option value="all">All divisions</option>
          {divisions.map((division) => <option key={division} value={division}>{division}</option>)}
        </select>
      </div>

      <div className="approval-list">
        {pending.map((gate) => (
          <article className="approval-card" key={gate.id}>
            <div>
              <span className={`status-pill ${gate.riskLevel ?? "high"}`}>{gate.riskLevel ?? "high"} risk</span>
              <h3>{gate.approvalType}</h3>
              <p>{gate.summary || gate.reason}</p>
              <p className="meta-line">{gate.requestingAgent ?? "Alfonzo - Boss Agent"} / {gate.division ?? "Command"} / {gate.createdAt}</p>
            </div>
            <div className="approval-detail">
              <strong>Requested action</strong>
              <span>{gate.requestedAction}</span>
              <strong>Payload preview</strong>
              <span>{gate.payloadPreview || "No payload preview provided."}</span>
              <strong>Expected result</strong>
              <span>{gate.expectedResult || "The requested action remains blocked until approval."}</span>
              <strong>Rollback / undo</strong>
              <span>{gate.rollbackNote || "Review provider-specific rollback before approving live actions."}</span>
            </div>
            <div className="button-row">
              <button className="primary-button" onClick={() => onApprove(gate.id)} type="button"><CheckCircle2 size={15} />Approve</button>
              <button className="danger-button" onClick={() => onReject(gate.id)} type="button"><XCircle size={15} />Reject</button>
            </div>
          </article>
        ))}
        {!pending.length && <div className="empty-state"><ShieldAlert size={18} />No pending approvals match the current filters.</div>}
      </div>

      <section className="mini-panel">
        <h3>Approval History</h3>
        <div className="compact-table">
          {history.slice(0, 12).map((gate) => (
            <div className="table-row" key={gate.id}>
              <strong>{gate.approvalType}</strong>
              <span>{gate.status}</span>
              <span>{gate.division ?? "Command"}</span>
              <span>{gate.decidedAt ?? gate.createdAt}</span>
            </div>
          ))}
        </div>
      </section>
    </section>
  );
}
