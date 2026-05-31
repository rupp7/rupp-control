import { BrainCircuit, Check, PauseCircle, Play, ShieldAlert, Workflow } from "lucide-react";
import { useState } from "react";
import type { AgentFeedbackRating, ApprovalGate, MissionFeedbackRating, MissionPlanDetail, OrchestratorRun, RecommendationDecision } from "../../types/mission";
import { formatDateTime } from "../../utils/time";

interface AutonomousOperationsPanelProps {
  missionPlan?: MissionPlanDetail;
  approvalGates: ApprovalGate[];
  orchestratorRuns: OrchestratorRun[];
  onCreatePlan: (goal: string) => void;
  onRunSafeSteps: () => void;
  onApproveGate: (gateId: string) => void;
  onRejectGate: (gateId: string) => void;
  onMissionFeedback: (missionPlanId: string, rating: MissionFeedbackRating) => void;
  onAgentFeedback: (step: MissionPlanDetail["steps"][number], rating: AgentFeedbackRating) => void;
  onRecommendationFeedback: (text: string, decision: RecommendationDecision) => void;
}

const defaultGoal = "Find Florida businesses that could use web services or social media marketing.";

export function AutonomousOperationsPanel({
  missionPlan,
  approvalGates,
  orchestratorRuns,
  onCreatePlan,
  onRunSafeSteps,
  onApproveGate,
  onRejectGate,
  onMissionFeedback,
  onAgentFeedback,
  onRecommendationFeedback,
}: AutonomousOperationsPanelProps) {
  const [goal, setGoal] = useState(defaultGoal);
  const latestRun = orchestratorRuns[0];
  const planGates = missionPlan
    ? approvalGates.filter((gate) => gate.missionPlanId === missionPlan.id)
    : approvalGates.filter((gate) => gate.status === "pending");

  return (
    <section className="panel autonomous-panel">
      <div className="section-heading autonomous-heading">
        <div>
          <span className="eyebrow">Autonomous Operations</span>
          <h2>Alfonzo - Boss Agent</h2>
        </div>
        <span className={`status-pill status-${missionPlan?.status ?? "planned"}`}>
          {missionPlan?.status.replace(/_/g, " ") ?? "planning"}
        </span>
      </div>

      <div className="autonomous-command">
        <BrainCircuit size={18} />
        <textarea value={goal} onChange={(event) => setGoal(event.target.value)} rows={3} />
      </div>
      <div className="autonomous-actions">
        <button className="primary-button" onClick={() => onCreatePlan(goal)} type="button">
          <Workflow size={15} />
          Have Alfonzo Build Mission Plan
        </button>
        <button className="secondary-button" disabled={!missionPlan} onClick={onRunSafeSteps} type="button">
          <Play size={15} />
          Run Safe Steps
        </button>
      </div>

      {missionPlan ? (
        <div className="mission-plan-view">
          <div className="boss-review">
            <span className="eyebrow">Mission Plan</span>
            <p>
              <strong>{missionPlan.title}</strong> / {missionPlan.originalGoal}
            </p>
            <p>
              Created by {missionPlan.createdBy}. Safe research, scoring, drafting, ranking, and logging may run automatically.
              External actions pause for approval.
            </p>
            <div className="feedback-row">
              {[
                ["excellent", "Excellent"],
                ["useful", "Useful"],
                ["not_useful", "Not Useful"],
                ["failed", "Failed"],
                ["too_manual", "Too Manual"],
                ["too_risky", "Too Risky"],
              ].map(([value, label]) => (
                <button key={value} onClick={() => onMissionFeedback(missionPlan.id, value as MissionFeedbackRating)} type="button">{label}</button>
              ))}
            </div>
            <div className="feedback-row">
              {[
                ["accepted", "Accept"],
                ["rejected", "Reject"],
                ["modified", "Modify"],
                ["ignored", "Ignore"],
              ].map(([value, label]) => (
                <button key={value} onClick={() => onRecommendationFeedback(`${missionPlan.title}: ${latestRun?.summary ?? missionPlan.originalGoal}`, value as RecommendationDecision)} type="button">{label} Recommendation</button>
              ))}
            </div>
          </div>

          <div className="step-list">
            {missionPlan.steps.map((step) => (
              <article className="step-card" key={step.id}>
                <div className="card-title-row">
                  <h3>{step.stepNumber}. {step.title}</h3>
                  <span className={`status-pill status-${step.status}`}>{step.status.replace(/_/g, " ")}</span>
                </div>
                <p>{step.description}</p>
                <div className="lead-meta-grid">
                  <span>Division: {step.division}</span>
                  <span>Agent: {step.assignedAgent}</span>
                  <span>Model: {step.selectedProvider ?? "not routed"} / {step.selectedModel ?? "stub"}</span>
                  <span>Execution: {(step.executionMode ?? "placeholder").replace(/_/g, " ")}</span>
                  <span>Fallback: {step.fallbackUsed ? "yes" : "no"}</span>
                  <span>Duration: {step.durationMs ? `${step.durationMs}ms` : "n/a"}</span>
                  <span>Timeout: {step.timeoutSeconds ? `${step.timeoutSeconds}s` : "n/a"}</span>
                  <span>Risk: {step.riskLevel}</span>
                  <span>Approval: {step.approvalRequired ? "required" : "not required"}</span>
                  <span>Dependencies: {step.dependsOnStepIds.length}</span>
                  <span>Tools: {step.requiredTools.length ? step.requiredTools.join(", ") : "none"}</span>
                  <span>Tool access: {step.toolAccessStatus.replace(/_/g, " ")}</span>
                  <span>Tool records: {step.toolExecutionIds.length}</span>
                </div>
                {step.blockedReason && <p>{step.blockedReason}</p>}
                {step.approvalGateId && <p>Approval gate: {step.approvalGateId}</p>}
                {step.routeReason && <p>{step.routeReason}</p>}
                {step.settingInfluence && <p>{step.settingInfluence}</p>}
                {step.fallbackReason && <p>{step.fallbackReason}</p>}
                {step.output?.["executionPreview"] !== undefined && <p>{String(step.output["executionPreview"])}</p>}
                {step.output?.["fallbackReason"] !== undefined && <p>{String(step.output["fallbackReason"])}</p>}
                {step.output?.["settingInfluence"] !== undefined && <p>{String(step.output["settingInfluence"])}</p>}
                {step.error && <p>{step.error}</p>}
                <div className="feedback-row">
                  {[
                    ["excellent", "Excellent"],
                    ["useful", "Useful"],
                    ["not_useful", "Not Useful"],
                    ["wrong", "Wrong"],
                    ["risky", "Risky"],
                    ["low_quality", "Low Quality"],
                  ].map(([value, label]) => (
                    <button key={value} onClick={() => onAgentFeedback(step, value as AgentFeedbackRating)} type="button">{label}</button>
                  ))}
                </div>
              </article>
            ))}
          </div>
        </div>
      ) : (
        <div className="operator-standby">No mission plan yet. Give Alfonzo a high-level objective and let the backend planner create the steps.</div>
      )}

      <div className="intelligence-subgrid">
        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Approval Gates</h3>
            <ShieldAlert size={16} />
          </div>
          {planGates.length === 0 ? (
            <p className="meta-line">No approval gates created yet.</p>
          ) : (
            planGates.slice(0, 5).map((gate) => (
              <article className="compact-record" key={gate.id}>
                <strong>{gate.approvalType.replace(/_/g, " ")} / {gate.status}</strong>
                <p>{gate.reason}</p>
                <p>{gate.requestedAction}</p>
                {gate.status === "pending" && (
                  <div className="approval-inline-actions">
                    <button onClick={() => onApproveGate(gate.id)} type="button"><Check size={14} />Approve</button>
                    <button onClick={() => onRejectGate(gate.id)} type="button"><PauseCircle size={14} />Reject</button>
                  </div>
                )}
              </article>
            ))
          )}
        </section>

        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Run Log</h3>
            <span className="eyebrow">{orchestratorRuns.length} runs</span>
          </div>
          {latestRun ? (
            <>
              <article className="compact-record">
                <strong>{latestRun.status.replace(/_/g, " ")}</strong>
                <p>{latestRun.summary}</p>
                <span className="meta-line">{formatDateTime(latestRun.startedAt)}</span>
              </article>
              {latestRun.logs.slice(0, 5).map((log) => (
                <p className="run-log-line" key={log.id}>{log.message}</p>
              ))}
            </>
          ) : (
            <p className="meta-line">No orchestrator run history yet.</p>
          )}
        </section>
      </div>
    </section>
  );
}
