import { ShieldCheck } from "lucide-react";
import type { Agent, Mission } from "../../types/mission";
import { formatDateTime } from "../../utils/time";

interface ApprovalPanelProps {
  missions: Mission[];
  agents: Agent[];
  onApprove: (missionId: string) => void;
  onReject: (missionId: string) => void;
}

export function ApprovalPanel({ missions, agents, onApprove, onReject }: ApprovalPanelProps) {
  const approvalMissions = missions.filter(
    (mission) => mission.requiresApproval || mission.status === "needs approval",
  );

  return (
    <section className="panel approval-panel">
      <div className="section-heading">
        <span className="eyebrow">Human Gate</span>
        <h2>Approvals</h2>
      </div>
      <div className="approval-list">
        {approvalMissions.length === 0 ? (
          <div className="empty-state">No approval-gated missions.</div>
        ) : (
          approvalMissions.map((mission) => {
            const agent = agents.find((candidate) => candidate.id === mission.assignedAgentId);

            return (
              <article className="approval-item" key={mission.id}>
                <div className="card-title-row">
                  <h3>{mission.title}</h3>
                  <ShieldCheck size={17} />
                </div>
                <p>{agent?.name ?? "Unassigned"} / {mission.status}</p>
                <span>{formatDateTime(mission.updatedAt)}</span>
                <div className="approval-actions">
                  <button onClick={() => onApprove(mission.id)} type="button">
                    Approve
                  </button>
                  <button onClick={() => onReject(mission.id)} type="button">
                    Reject
                  </button>
                </div>
              </article>
            );
          })
        )}
      </div>
    </section>
  );
}
