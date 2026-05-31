import { AlertTriangle, BrainCircuit, CheckCircle2, Play, SendHorizontal, ShieldAlert, Workflow } from "lucide-react";
import { useState } from "react";
import type { ActivityLogEntry, ApprovalGate, CommandCenterResponse, ExecutionSettings, ExecutionStatus, MissionPlanDetail } from "../../types/mission";

interface AlfonzoCommandCenterProps {
  latestResponse?: CommandCenterResponse;
  missionPlan?: MissionPlanDetail;
  approvalGates: ApprovalGate[];
  recentActivity: ActivityLogEntry[];
  activeMissionCount: number;
  pendingApprovalCount: number;
  executionSettings?: ExecutionSettings;
  executionStatus?: ExecutionStatus;
  alfonzoStatusLabel: string;
  onSubmitCommand: (command: string) => void;
  onRunSafeSteps: () => void;
}

const examples = [
  "Find Florida businesses that need website help.",
  "Research Etsy product ideas for Printify.",
  "Create a content plan for a local web services brand.",
  "Check what agents are capable of right now.",
  "Run a safe market scan.",
  "Show me what needs approval.",
  "What should we focus on next?",
];

export function AlfonzoCommandCenter({
  latestResponse,
  missionPlan,
  approvalGates,
  recentActivity,
  activeMissionCount,
  pendingApprovalCount,
  executionSettings,
  executionStatus,
  alfonzoStatusLabel,
  onSubmitCommand,
  onRunSafeSteps,
}: AlfonzoCommandCenterProps) {
  const [command, setCommand] = useState("");
  const pendingGates = approvalGates.filter((gate) => gate.status === "pending");
  const classification = latestResponse?.classification;
  const recommendedNextMove =
    latestResponse?.recommendedNextActions[0]
    ?? (pendingApprovalCount > 0 ? "Review pending approval gates." : "Give Alfonzo one concrete outcome to plan.");

  function submit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmed = command.trim();
    if (!trimmed) return;
    onSubmitCommand(trimmed);
    setCommand("");
  }

  return (
    <section className="panel command-center-panel">
      <div className="section-heading command-center-heading">
        <div>
          <span className="eyebrow">Command Center</span>
          <h2>Alfonzo Command Center</h2>
        </div>
        <span className={`status-pill status-${executionStatus?.ollamaConnected ? "completed" : "queued"}`}>
          {executionStatus?.ollamaConnected ? "real model available" : "fallback ready"}
        </span>
      </div>

      <p className="section-purpose">
        Tell Alfonzo what outcome you want. He classifies the request, routes it to a division, checks tools, creates a plan, runs safe steps, and stops at approval gates.
      </p>

      <form className="operator-command command-center-input" onSubmit={submit}>
        <BrainCircuit size={18} />
        <input
          value={command}
          onChange={(event) => setCommand(event.target.value)}
          placeholder="State the objective. Alfonzo handles division routing, tools, agents, and approvals."
        />
        <button aria-label="Submit command" type="submit">
          <SendHorizontal size={18} />
        </button>
      </form>

      <div className="example-command-grid">
        {examples.map((example) => (
          <button key={example} onClick={() => setCommand(example)} type="button">{example}</button>
        ))}
      </div>

      <div className="command-summary-grid">
        <article className="mini-panel">
          <div className="card-title-row">
            <h3>System</h3>
            <CheckCircle2 size={15} />
          </div>
          <div className="lead-meta-grid">
            <span>Mode: {executionSettings?.mode?.replace(/_/g, " ") ?? "unknown"}</span>
            <span>{alfonzoStatusLabel}</span>
            <span>Active missions: {activeMissionCount}</span>
            <span>Needs approval: {pendingApprovalCount}</span>
          </div>
        </article>

        <article className="mini-panel recommended-next-card">
          <div className="card-title-row">
            <h3>Recommended Next Move</h3>
            <Workflow size={15} />
          </div>
          <p>{recommendedNextMove}</p>
          <button className="primary-button" disabled={!missionPlan} onClick={onRunSafeSteps} type="button">
            <Play size={15} />
            Run Safe Steps
          </button>
        </article>
      </div>

      {classification && (
        <div className="command-output-grid">
          <article className="mini-panel">
            <div className="card-title-row">
              <h3>Routing Preview</h3>
              <Workflow size={15} />
            </div>
            <div className="lead-meta-grid">
              <span>Division: {classification.detectedDivision}</span>
              <span>Intent: {classification.detectedIntent.replace(/_/g, " ")}</span>
              <span>Workflow: {classification.recommendedWorkflow}</span>
              <span>Risk: {classification.riskLevel}</span>
              <span>Approval: {classification.approvalRequired ? "required" : "not required"}</span>
              <span>Can run now: {classification.canRunNow ? "yes" : "limited"}</span>
            </div>
            <p>{classification.nextAction}</p>
          </article>

          <article className="mini-panel">
            <div className="card-title-row">
              <h3>Required Agents</h3>
              <BrainCircuit size={15} />
            </div>
            <div className="tag-cloud">
              {classification.requiredAgents.map((agent) => <span key={agent}>{agent}</span>)}
            </div>
          </article>

          <article className="mini-panel">
            <div className="card-title-row">
              <h3>Tool Access</h3>
              <ShieldAlert size={15} />
            </div>
            <div className="tag-cloud">
              {classification.requiredTools.map((tool) => <span key={tool}>{tool}</span>)}
            </div>
            {latestResponse.toolWarnings.length > 0 && latestResponse.toolWarnings.map((warning) => (
              <p className="warning-line" key={warning}><AlertTriangle size={13} />{warning}</p>
            ))}
          </article>

          <article className="mini-panel">
            <div className="card-title-row">
              <h3>What Alfonzo Did</h3>
              <CheckCircle2 size={15} />
            </div>
            {latestResponse.timeline.map((event) => <p className="run-log-line" key={event}>{event}</p>)}
          </article>
        </div>
      )}

      <div className="intelligence-subgrid">
        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Needs Approval</h3>
            <ShieldAlert size={15} />
          </div>
          {pendingGates.length === 0 ? <p className="meta-line">No pending approval gates.</p> : pendingGates.slice(0, 4).map((gate) => (
            <article className="compact-record" key={gate.id}>
              <strong>{gate.approvalType.replace(/_/g, " ")}</strong>
              <p>{gate.requestedAction}</p>
            </article>
          ))}
        </section>

        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Recent Important Activity</h3>
            <span className="eyebrow">{recentActivity.length} logs</span>
          </div>
          {recentActivity.slice(0, 6).map((entry) => <p className="run-log-line" key={entry.id}>{entry.message}</p>)}
        </section>
      </div>
    </section>
  );
}
