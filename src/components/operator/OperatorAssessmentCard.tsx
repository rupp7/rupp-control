import { AlertTriangle, Check, PlusCircle } from "lucide-react";
import type { Agent, OperatorAssessment } from "../../types/mission";
import { formatDateTime } from "../../utils/time";

interface OperatorAssessmentCardProps {
  assessment: OperatorAssessment;
  agents: Agent[];
  onAddMission: (assessment: OperatorAssessment) => void;
}

export function OperatorAssessmentCard({ assessment, agents, onAddMission }: OperatorAssessmentCardProps) {
  const agent = agents.find((candidate) => candidate.id === assessment.suggestedAgentId);

  return (
    <article className="assessment-card">
      <div className="card-title-row">
        <h3>Operator Assessment</h3>
        <span className={`priority priority-${assessment.riskLevel}`}>{assessment.riskLevel} risk</span>
      </div>
      <dl>
        <div>
          <dt>Brutal assessment</dt>
          <dd>{assessment.brutalAssessment}</dd>
        </div>
        <div>
          <dt>Best next move</dt>
          <dd>{assessment.bestNextMove}</dd>
        </div>
        <div>
          <dt>Suggested agent</dt>
          <dd>{agent?.name ?? "Operator Agent"}</dd>
        </div>
        <div>
          <dt>Approval</dt>
          <dd className="inline-verdict">
            {assessment.approvalRequired ? <AlertTriangle size={15} /> : <Check size={15} />}
            {assessment.approvalRequired ? "Required" : "Not required"}
          </dd>
        </div>
      </dl>
      <div className="suggested-mission">
        <span className="eyebrow">Suggested mission</span>
        <strong>{assessment.suggestedMission.title}</strong>
        <p>{assessment.suggestedMission.description}</p>
      </div>
      <div className="assessment-footer">
        <span>{formatDateTime(assessment.createdAt)}</span>
        <button onClick={() => onAddMission(assessment)} type="button">
          <PlusCircle size={16} />
          Add to queue
        </button>
      </div>
    </article>
  );
}
