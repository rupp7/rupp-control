import { Boxes, CheckCircle2, Play, RefreshCw, ShieldAlert, Star, XCircle } from "lucide-react";
import { useMemo, useState } from "react";
import type {
  AgentArtifact,
  AgentWorkspace,
  AgentWorkspaceEvent,
  EndToEndWorkflowRun,
  ModelRouteDecision,
  ToolDefinition,
  WorkflowTemplate,
} from "../../types/mission";

interface AgentHubsPanelProps {
  workspaces: AgentWorkspace[];
  events: AgentWorkspaceEvent[];
  artifacts: AgentArtifact[];
  workflowTemplates: WorkflowTemplate[];
  workflowRuns: EndToEndWorkflowRun[];
  routeDecisions: ModelRouteDecision[];
  tools: ToolDefinition[];
  onRefresh: () => void;
  onStartLocalBusinessPipeline: (input: { goal: string; city: "Jacksonville" | "Tallahassee" | "Orlando" | "Tampa" | "all"; category?: string }) => void;
  onReviewArtifact: (artifactId: string) => void;
  onApproveArtifact: (artifactId: string) => void;
  onRejectArtifact: (artifactId: string) => void;
}

export function AgentHubsPanel({
  workspaces,
  events,
  artifacts,
  workflowTemplates,
  workflowRuns,
  routeDecisions,
  tools,
  onRefresh,
  onStartLocalBusinessPipeline,
  onReviewArtifact,
  onApproveArtifact,
  onRejectArtifact,
}: AgentHubsPanelProps) {
  const [goal, setGoal] = useState("Find a local business and prepare website/social service assets.");
  const [city, setCity] = useState<"Jacksonville" | "Tallahassee" | "Orlando" | "Tampa" | "all">("Jacksonville");
  const [category, setCategory] = useState("");
  const localTemplate = workflowTemplates.find((template) => template.id === "local-business-service-pipeline");
  const latestRun = workflowRuns[0];

  const eventsByAgent = useMemo(() => groupBy(events, (event) => event.agentName), [events]);
  const artifactsByAgent = useMemo(() => groupBy(artifacts, (artifact) => artifact.agentName), [artifacts]);

  return (
    <section className="panel-card wide-panel agent-hubs-panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">Agent Hubs</span>
          <h2>Workspaces + End-to-End Workflow Engine</h2>
        </div>
        <button className="secondary-button" onClick={onRefresh} type="button"><RefreshCw size={15} />Refresh</button>
      </div>

      <div className="mini-panel emphasis-panel">
        <div className="panel-header compact-header">
          <div>
            <span className="eyebrow">Workflow Template</span>
            <h3><Boxes size={16} /> Local Business Service Pipeline</h3>
          </div>
          <strong>{localTemplate ? `${localTemplate.steps.length} steps` : "not loaded"}</strong>
        </div>
        <p className="meta-line">
          Find a lead, prepare local service assets, QA/review them, draft outreach, and create an approval gate before contact. No email is sent.
        </p>
        <div className="form-grid">
          <input value={goal} onChange={(event) => setGoal(event.target.value)} placeholder="Pipeline goal" />
          <select value={city} onChange={(event) => setCity(event.target.value as typeof city)}>
            <option value="Jacksonville">Jacksonville</option>
            <option value="Tallahassee">Tallahassee</option>
            <option value="Orlando">Orlando</option>
            <option value="Tampa">Tampa</option>
            <option value="all">All Florida Targets</option>
          </select>
          <input value={category} onChange={(event) => setCategory(event.target.value)} placeholder="Optional category" />
          <button className="primary-button" onClick={() => onStartLocalBusinessPipeline({ goal, city, category: category || undefined })} type="button"><Play size={15} />Start Pipeline</button>
        </div>
        {latestRun ? (
          <div className="result-card">
            <strong>{latestRun.name}: {latestRun.status.replace(/_/g, " ")}</strong>
            <p>{latestRun.summary}</p>
            <div className="status-strip">
              <div><strong>{latestRun.stepResults.length}</strong><span>steps</span></div>
              <div><strong>{latestRun.artifactsCreated.length}</strong><span>artifacts</span></div>
              <div><strong>{latestRun.approvalsCreated.length}</strong><span>approvals</span></div>
              <div><strong>{latestRun.learningSummary ? "yes" : "no"}</strong><span>learning</span></div>
            </div>
          </div>
        ) : null}
      </div>

      <div className="agent-hub-grid">
        {workspaces.map((workspace) => {
          const recentEvents = eventsByAgent[workspace.agentName]?.slice(0, 3) ?? [];
          const agentArtifacts = artifactsByAgent[workspace.agentName]?.slice(0, 3) ?? [];
          const route = routeDecisions.find((decision) => decision.agentName === workspace.agentName);
          const availableTools = tools.filter((tool) => tool.allowedAgents.includes(workspace.agentName) && ["available", "connected", "enabled"].includes(tool.status));
          const blockedTools = tools.filter((tool) => tool.allowedAgents.includes(workspace.agentName) && ["disabled", "not_configured", "disconnected", "error", "unavailable"].includes(tool.status));
          return (
            <article className={`agent-hub-card status-${workspace.status.replace(/_/g, "-")}`} key={workspace.id}>
              <div className="agent-hub-header">
                <div>
                  <h3>{workspace.agentName}</h3>
                  <span>{workspace.division}</span>
                </div>
                <strong>{workspace.status.replace(/_/g, " ")}</strong>
              </div>
              <p>{workspace.currentTaskSummary || workspace.role}</p>
              <div className="status-strip compact-status">
                <div><strong>{workspace.level}</strong><span>level</span></div>
                <div><strong>{workspace.xp}</strong><span>XP</span></div>
                <div><strong>{workspace.reliabilityScore}</strong><span>reliability</span></div>
                <div><strong>{workspace.usefulnessScore}</strong><span>useful</span></div>
              </div>
              <div className="detail-grid">
                <span>Provider/model</span><strong>{route ? `${route.selectedProvider}/${route.selectedModel}` : "no recent route"}</strong>
                <span>Tools available</span><strong>{availableTools.length}</strong>
                <span>Tools blocked</span><strong>{blockedTools.length}</strong>
                <span>Approvals requested</span><strong>{workspace.totalApprovalsRequested}</strong>
              </div>
              <div className="agent-hub-subsection">
                <strong>Recent events</strong>
                {recentEvents.length ? recentEvents.map((event) => <span key={event.id}>{event.eventType}: {event.title}</span>) : <span>No events yet.</span>}
              </div>
              <div className="agent-hub-subsection">
                <strong>Artifacts</strong>
                {agentArtifacts.length ? agentArtifacts.map((artifact) => <span key={artifact.id}>{artifact.artifactType.replace(/_/g, " ")}: {artifact.status}</span>) : <span>No artifacts yet.</span>}
              </div>
            </article>
          );
        })}
      </div>

      <div className="mini-panel">
        <h3><Star size={16} /> Artifact Review Queue</h3>
        <div className="compact-table">
          {artifacts.slice(0, 12).map((artifact) => (
            <div className="table-row artifact-row" key={artifact.id}>
              <strong>{artifact.title}</strong>
              <span>{artifact.agentName}</span>
              <span>{artifact.artifactType.replace(/_/g, " ")}</span>
              <span>{artifact.sourceType} / {artifact.status}</span>
              <div className="button-row">
                <button className="secondary-button" onClick={() => onReviewArtifact(artifact.id)} type="button"><CheckCircle2 size={14} />Review</button>
                <button className="secondary-button" onClick={() => onApproveArtifact(artifact.id)} type="button">Approve</button>
                <button className="secondary-button danger-button" onClick={() => onRejectArtifact(artifact.id)} type="button"><XCircle size={14} />Reject</button>
              </div>
            </div>
          ))}
          {!artifacts.length ? <p className="meta-line">No artifacts yet. Start the Local Business Service Pipeline to create drafts, QA reports, risk reviews, and outreach drafts.</p> : null}
        </div>
      </div>

      <div className="warning-band">
        <span><ShieldAlert size={14} /> External contact, email sending, publishing, domain purchases, paid tools, and production deployment remain approval-gated and disabled unless a future configured tool is explicitly approved.</span>
      </div>
    </section>
  );
}

function groupBy<T>(items: T[], keyFn: (item: T) => string): Record<string, T[]> {
  return items.reduce<Record<string, T[]>>((groups, item) => {
    const key = keyFn(item);
    groups[key] = groups[key] ? [...groups[key], item] : [item];
    return groups;
  }, {});
}
