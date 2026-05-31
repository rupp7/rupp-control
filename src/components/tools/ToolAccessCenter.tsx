import { Lock, ShieldCheck, SlidersHorizontal, Wrench } from "lucide-react";
import type {
  AgentExecutionResult,
  AgentPerformanceSummary,
  AgentRuntimeProfile,
  ToolAccessDecision,
  ToolDefinition,
  ToolExecutionRecord,
  ToolPermission,
} from "../../types/mission";

interface ToolAccessCenterProps {
  tools: ToolDefinition[];
  permissions: ToolPermission[];
  executions: ToolExecutionRecord[];
  decisions: ToolAccessDecision[];
  profiles: AgentRuntimeProfile[];
  latestExecutions: AgentExecutionResult[];
  performance: AgentPerformanceSummary[];
  onRefresh: () => void;
  onTestSafeTool: (toolId: string) => void;
}

export function ToolAccessCenter({
  tools,
  permissions,
  executions,
  decisions,
  profiles,
  latestExecutions,
  performance,
  onRefresh,
  onTestSafeTool,
}: ToolAccessCenterProps) {
  const enabledTools = tools.filter((tool) => tool.status === "available" || tool.status === "connected");
  const blockedTools = tools.filter((tool) => ["disabled", "not_configured", "disconnected", "error"].includes(tool.status));

  return (
    <section className="panel tool-access-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">Tools & Access</span>
          <h2>Tool Access Center</h2>
        </div>
        <button className="secondary-button" onClick={onRefresh} type="button">
          <SlidersHorizontal size={15} />
          Refresh Tool Status
        </button>
      </div>

      <p className="section-purpose">
        See what agents can actually use. Safe local tools can run automatically; external-facing, paid, destructive, or disabled tools are blocked or approval-gated.
      </p>

      <div className="command-summary-grid">
        <article className="mini-panel">
          <strong>{enabledTools.length}</strong>
          <p>Available or connected tools</p>
        </article>
        <article className="mini-panel">
          <strong>{blockedTools.length}</strong>
          <p>Blocked, disabled, or not configured</p>
        </article>
        <article className="mini-panel">
          <strong>{decisions.filter((decision) => decision.decision === "approval_required").length}</strong>
          <p>Approval-required decisions</p>
        </article>
      </div>

      <article className="mini-panel system-capability-summary">
        <div className="card-title-row">
          <h3>What Mission Control Can Do Right Now</h3>
          <ShieldCheck size={15} />
        </div>
        <div className="tag-cloud">
          <span>Alfonzo can plan and delegate</span>
          <span>Agents can use deterministic fallback</span>
          <span>Ollama can run when healthy</span>
          <span>SQLite stores operational memory</span>
          <span>Florida intelligence workflows can run locally</span>
          <span>Outreach can be drafted only</span>
          <span>Email sending is blocked</span>
          <span>Store publishing is not configured</span>
          <span>Trading execution is disabled</span>
        </div>
      </article>

      <div className="tool-grid">
        {tools.map((tool) => (
          <article className="compact-record tool-card" key={tool.id}>
            <div className="card-title-row">
              <strong>{tool.name}</strong>
              <span className={`status-pill status-${tool.status}`}>{tool.status.replace(/_/g, " ")}</span>
            </div>
            <p>{tool.description}</p>
            <div className="lead-meta-grid">
              <span>Category: {tool.category}</span>
              <span>Risk: {tool.riskLevel}</span>
              <span>Autonomy: {tool.autonomyLevel.replace(/_/g, " ")}</span>
              <span>Configured: {tool.configured ? "yes" : "no"}</span>
              <span>Read: {tool.readOnly ? "yes" : "no"}</span>
              <span>Draft only: {tool.draftOnly ? "yes" : "no"}</span>
              <span>External: {tool.externalFacing ? "yes" : "no"}</span>
              <span>Paid: {tool.paidAction ? "yes" : "no"}</span>
            </div>
            <p>{tool.notes}</p>
            <div className="tag-cloud">
              {tool.allowedAgents.slice(0, 5).map((agent) => <span key={agent}>{agent}</span>)}
            </div>
            <button
              className="secondary-button"
              disabled={tool.status !== "available" && tool.status !== "connected"}
              onClick={() => onTestSafeTool(tool.id)}
              type="button"
            >
              <Wrench size={14} />
              Test Safe Use
            </button>
          </article>
        ))}
      </div>

      <div className="runtime-grid">
        <section className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Agent Capability Cards</h3>
            <ShieldCheck size={15} />
          </div>
          {profiles.map((profile) => {
            const agentPermissions = permissions.filter((permission) =>
              (permission.agentName === profile.agentName || permission.agentName === "*")
              && (permission.division === profile.division || permission.division === "*")
            );
            const agentTools = tools.filter((tool) => agentPermissions.some((permission) => permission.toolId === tool.id));
            const lastExecution = latestExecutions.find((execution) => execution.agentName === profile.agentName);
            const summary = performance.find((item) => item.agentName === profile.agentName);
            return (
              <article className="compact-record" key={profile.id}>
                <strong>{profile.agentName}</strong>
                <p>{profile.role}</p>
                <div className="lead-meta-grid">
                  <span>Division: {profile.division}</span>
                  <span>Autonomy: {profile.autonomyLevel.replace(/_/g, " ")}</span>
                  <span>Can run now: {agentTools.filter((tool) => tool.status === "available" || tool.status === "connected").length}</span>
                  <span>Approval tools: {agentTools.filter((tool) => tool.requiresApprovalForUse || tool.externalFacing).length}</span>
                  <span>Last execution: {lastExecution?.executionMode.replace(/_/g, " ") ?? "none"}</span>
                  <span>Quality: {summary?.averageQualityScore ?? "n/a"}</span>
                </div>
                <div className="tag-cloud">
                  {agentTools.map((tool) => <span key={tool.id}>{tool.name}</span>)}
                </div>
              </article>
            );
          })}
        </section>

        <section className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Recent Tool Executions</h3>
            <Wrench size={15} />
          </div>
          {executions.slice(0, 10).map((execution) => (
            <article className="compact-record" key={execution.id}>
              <strong>{execution.toolName}</strong>
              <p>{execution.agentName}: {execution.actionType}</p>
              <div className="lead-meta-grid">
                <span>Status: {execution.status.replace(/_/g, " ")}</span>
                <span>Risk: {execution.riskLevel}</span>
                <span>Approval: {execution.approvalRequired ? "required" : "not required"}</span>
              </div>
              <p>{execution.outputPreview || execution.error}</p>
            </article>
          ))}
          {executions.length === 0 && <p className="meta-line">No tool executions recorded yet.</p>}
        </section>

        <section className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Recent Access Decisions</h3>
            <Lock size={15} />
          </div>
          {decisions.slice(0, 10).map((decision) => (
            <article className="compact-record" key={decision.id}>
              <strong>{decision.toolName} / {decision.decision.replace(/_/g, " ")}</strong>
              <p>{decision.agentName}: {decision.requestedAction}</p>
              <p>{decision.reason}</p>
            </article>
          ))}
          {decisions.length === 0 && <p className="meta-line">No tool access decisions recorded yet.</p>}
        </section>
      </div>
    </section>
  );
}
