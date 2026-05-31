import { AlertTriangle, Check, PlusCircle } from "lucide-react";
import type { Agent, OperatorAssessment } from "../../types/mission";
import { formatDateTime } from "../../utils/time";

interface OperatorAssessmentCardProps {
  assessment: OperatorAssessment;
  agents: Agent[];
  onAddMission: (assessment: OperatorAssessment) => void;
}

export function OperatorAssessmentCard({ assessment, agents, onAddMission }: OperatorAssessmentCardProps) {
  const requiredTools = assessment.requiredTools ?? [];
  const blockers = assessment.blockers ?? [];
  const agent =
    agents.find((candidate) => candidate.name === assessment.assignedAgent) ??
    agents.find((candidate) => candidate.id === assessment.suggestedMission.assignedAgentId);

  return (
    <article className="assessment-card">
      <div className="card-title-row">
        <h3>Alfonzo - Boss Agent Assessment</h3>
        <span className={`priority priority-${assessment.riskLevel}`}>{assessment.riskLevel} risk</span>
      </div>
      <dl>
        <div>
          <dt>Brutal assessment</dt>
          <dd>{assessment.brutalAssessment}</dd>
        </div>
        <div>
          <dt>Objective</dt>
          <dd>{assessment.objective ?? "Convert the command into a concrete mission."}</dd>
        </div>
        <div>
          <dt>Assigned agent</dt>
          <dd>{agent?.name ?? assessment.assignedAgent}</dd>
        </div>
        <div>
          <dt>Approval</dt>
          <dd className="inline-verdict">
            {assessment.approvalRequired ? <AlertTriangle size={15} /> : <Check size={15} />}
            {assessment.approvalRequired ? "Required" : "Not required"}
          </dd>
        </div>
        <div>
          <dt>Next action</dt>
          <dd>{assessment.nextAction ?? "Create a scoped local mission."}</dd>
        </div>
        <div>
          <dt>Reason</dt>
          <dd>{assessment.reason ?? "Local deterministic Alfonzo assessment."}</dd>
        </div>
        <div>
          <dt>Execution</dt>
          <dd>
            {(assessment.executionMode ?? "deterministic_fallback").replace(/_/g, " ")} / {assessment.selectedProvider ?? "browser-local"} / {assessment.selectedModel ?? "rule-based-triage"}
          </dd>
        </div>
        <div>
          <dt>Route</dt>
          <dd>{assessment.routeReason ?? "No backend route information available."}</dd>
        </div>
      </dl>
      <div className="suggested-mission">
        <span className="eyebrow">Suggested mission</span>
        <strong>{assessment.recommendedMission ?? assessment.suggestedMission.title}</strong>
        <p>{assessment.suggestedMission.description}</p>
        <div className="assessment-tags">
          {requiredTools.map((tool) => (
            <span key={tool}>{tool}</span>
          ))}
        </div>
        {blockers.length > 0 && (
          <div className="assessment-blockers">
            <span className="eyebrow">Blockers</span>
            {blockers.map((blocker) => (
              <p key={blocker}>{blocker}</p>
            ))}
          </div>
        )}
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
