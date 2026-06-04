import {
  Bot,
  Boxes,
  Brain,
  Code2,
  Database,
  Folder,
  GitBranch,
  Grid2X2,
  Inbox,
  Layers3,
  LockKeyhole,
  Mail,
  Play,
  RefreshCw,
  Search,
  Settings,
  Shield,
  Sparkles,
  Terminal,
  UserCircle2,
} from "lucide-react";
import { useMemo, useState } from "react";
import type { CSSProperties, FormEvent, ReactNode } from "react";
import type {
  AgentWorkspace,
  AgentWorkspaceEvent,
  ApprovalGate,
  EndToEndWorkflowRun,
  ModelRouteDecision,
  ToolExecutionRecord,
} from "../../types/mission";
import type { CommandFloorProps } from "./CommandFloor";

type FloorTab = "terminal" | "comms" | "events" | "problems" | "approvals";
type AgentKey = "alfonzo" | "local" | "mail" | "commerce" | "critic" | "qa" | "learning";
type Selection =
  | { kind: "agent"; id: AgentKey; label: string }
  | { kind: "station"; id: StationId; label: string };
type StationId = "alfonzo" | "local" | "mail" | "commerce" | "tools" | "learning" | "approval" | "builder" | "system";

type StationConfig = {
  id: StationId;
  title: string;
  subtitle: string;
  type: "desk" | "lab" | "mail" | "studio" | "vault" | "core" | "gate" | "code" | "server";
  tone: string;
  x: number;
  y: number;
  z: number;
  agent?: AgentKey;
  section: CommandFloorProps["onOpenSection"] extends (section: infer T) => void ? T : never;
};

type SceneAgent = {
  key: AgentKey;
  label: string;
  role: string;
  tone: string;
  x: number;
  y: number;
  z: number;
  scale: number;
  workspace?: AgentWorkspace;
  route?: ModelRouteDecision;
};

const stations: StationConfig[] = [
  { id: "alfonzo", title: "Alfonzo Command Desk", subtitle: "Boss Agent command console", type: "desk", tone: "blue", x: 48, y: 57, z: 8, agent: "alfonzo", section: "command" },
  { id: "local", title: "Local Business Lab", subtitle: "Florida intelligence + service pipeline", type: "lab", tone: "teal", x: 28, y: 43, z: 5, agent: "local", section: "divisions" },
  { id: "mail", title: "Mail/Admin Desk", subtitle: "Inbox review + draft mode", type: "mail", tone: "amber", x: 68, y: 45, z: 5, agent: "mail", section: "divisions" },
  { id: "commerce", title: "E-Commerce Studio", subtitle: "Ideas, pricing, listings", type: "studio", tone: "purple", x: 76, y: 28, z: 4, agent: "commerce", section: "divisions" },
  { id: "tools", title: "Tool Vault", subtitle: "Provider and tool readiness", type: "vault", tone: "blue", x: 18, y: 27, z: 3, section: "tools" },
  { id: "learning", title: "Learning Core", subtitle: "Memory and feedback", type: "core", tone: "green", x: 49, y: 27, z: 4, agent: "learning", section: "learning" },
  { id: "approval", title: "Approval Gate", subtitle: "Human review checkpoint", type: "gate", tone: "red", x: 78, y: 67, z: 6, agent: "critic", section: "live" },
  { id: "builder", title: "Builder/Code Bay", subtitle: "QA and local artifacts", type: "code", tone: "teal", x: 31, y: 70, z: 5, agent: "qa", section: "agents" },
  { id: "system", title: "System/Data Core", subtitle: "SQLite memory and health", type: "server", tone: "blue", x: 58, y: 76, z: 4, section: "system" },
];

const explorerTree = [
  ["agents", ["alfonzo-boss-agent", "local-business-scout", "mail-admin-agent", "ecommerce-agent", "critic-risk-agent", "qa-test-agent"]],
  ["workflows", ["local-business-service.flow", "mail-admin-review.flow", "ecommerce-opportunity.flow"]],
  ["providers", ["openai.env", "ollama.local", "gmail.oauth"]],
  ["artifacts", ["landing-page-drafts", "outreach-drafts", "inbox-summaries", "ecommerce-listings"]],
  ["configs", ["agents.yaml", "permissions.yaml", "cost-governance.yaml"]],
] as const;

export function CommandFloor3D(props: CommandFloorProps & { onUsePrototype?: () => void }) {
  const {
    workspaces,
    events,
    artifacts,
    workflowRuns,
    approvalGates,
    tools,
    toolExecutions,
    routeDecisions,
    alfonzoStatus,
    executionSettings,
    autonomousRunState,
    databaseStatus,
    openAIStatus,
    ollamaHealth,
    mailProviderStatus,
    costSummary,
    sourceReadiness,
    backendHealth,
    onRefresh,
    onApproveGate,
    onRejectGate,
    onSendCommand,
    onOpenSection,
    onUsePrototype,
  } = props;
  const [command, setCommand] = useState("");
  const [tab, setTab] = useState<FloorTab>("terminal");
  const [selection, setSelection] = useState<Selection>({ kind: "agent", id: "alfonzo", label: "Alfonzo" });
  const pendingApprovals = approvalGates.filter((gate) => gate.status === "pending");
  const connectedTools = tools.filter((tool) => ["available", "connected"].includes(tool.status));
  const blockedTools = tools.filter((tool) => ["disabled", "not_configured", "disconnected", "error"].includes(tool.status));
  const activeWorkflows = workflowRuns.filter((run) => ["planned", "running", "paused_for_approval"].includes(run.status));
  const routeByAgent = useMemo(() => latestRouteByAgent(routeDecisions), [routeDecisions]);
  const agents = useMemo(() => buildAgents(workspaces, routeByAgent), [workspaces, routeByAgent]);
  const activeAgents = agents.filter((agent) => agent.workspace && !["idle", "completed"].includes(agent.workspace.status));
  const logs = buildLogs({ events, approvals: approvalGates, toolExecutions, workflowRuns }).slice(0, 42);
  const selectedAgent = selection.kind === "agent" ? agents.find((agent) => agent.key === selection.id) : undefined;
  const selectedStation = selection.kind === "station" ? stations.find((station) => station.id === selection.id) : undefined;

  function submitCommand(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const value = command.trim();
    if (!value) return;
    setCommand("");
    void onSendCommand?.(value);
  }

  function openStation(station: StationConfig) {
    setSelection({ kind: "station", id: station.id, label: station.title });
    if (["tools", "mail", "commerce", "local", "learning", "approval", "system", "alfonzo"].includes(station.id)) {
      onOpenSection(station.section);
    }
  }

  return (
    <section className="floor3d-shell" aria-label="3D Agent Operations Floor">
      <header className="floor3d-titlebar">
        <div className="sams-window-title">
          <span className="traffic red" />
          <span className="traffic amber" />
          <span className="traffic green" />
          <strong>Mission Control</strong>
          <small>3D Agent Operations Floor</small>
        </div>
        <form className="sams-title-command floor3d-command" onSubmit={submitCommand}>
          <Search size={15} />
          <input value={command} onChange={(event) => setCommand(event.target.value)} placeholder="Ask Alfonzo, inspect an agent, or search operations..." />
          <kbd>⌘ K</kbd>
        </form>
        <div className="sams-title-actions">
          <span className={["connected", "configured", "enabled"].includes(backendHealth.status) ? "sams-live-dot online" : "sams-live-dot"} />
          <button onClick={() => void onSendCommand?.("Run safe operations in low-cost live pilot mode.")} type="button"><Play size={14} /> Run</button>
          <button onClick={onRefresh} type="button"><RefreshCw size={14} /></button>
          <button onClick={() => onOpenSection("system")} type="button"><Settings size={14} /></button>
          <span className="sams-account"><UserCircle2 size={20} /></span>
        </div>
      </header>

      <aside className="floor3d-icon-rail">
        <button className="brand" onClick={() => setSelection({ kind: "agent", id: "alfonzo", label: "Alfonzo" })} type="button"><Bot size={22} /></button>
        <button className="active" type="button"><Folder size={19} /></button>
        <button type="button"><Search size={19} /></button>
        <button onClick={() => onOpenSection("operations")} type="button"><GitBranch size={19} /></button>
        <button onClick={() => setSelection({ kind: "station", id: "alfonzo", label: "3D Floor" })} type="button"><Grid2X2 size={19} /></button>
        <button onClick={() => onOpenSection("tools")} type="button"><LockKeyhole size={19} /></button>
        <button onClick={() => onOpenSection("agents")} type="button"><Bot size={19} /></button>
        <button onClick={() => onOpenSection("system")} type="button"><Settings size={19} /></button>
        <div className="sams-rail-agent"><Bot size={20} /><span className="sams-live-dot online" /></div>
      </aside>

      <aside className="floor3d-explorer">
        <div className="sams-panel-heading">EXPLORER</div>
        <div className="sams-tree-root">▾ MISSION-CONTROL</div>
        {explorerTree.map(([section, items]) => (
          <div className="sams-tree-section" key={section}>
            <button type="button">▾ {section}</button>
            {items.map((item) => (
              <div className={`sams-tree-row ${item.includes("alfonzo") || item.includes("3d") ? "active" : ""}`} key={item}>
                {section === "agents" ? <Bot size={14} /> : section === "workflows" ? <GitBranch size={14} /> : section === "providers" ? <Sparkles size={14} /> : <Layers3 size={14} />}
                <strong>{item}</strong>
                <span>{item.includes("gmail") ? "U" : item.includes("cost") ? "M" : "●"}</span>
              </div>
            ))}
          </div>
        ))}
        <button className="sams-live-floor-link" onClick={onUsePrototype} type="button">Fallback to Prototype Floor</button>
      </aside>

      <main className="floor3d-main">
        <section className="floor3d-scene-panel">
          <div className="floor3d-scene-toolbar">
            <span>3D operations-floor.css</span>
            <span>{executionSettings?.mode?.replace(/_/g, " ") ?? "mode unknown"}</span>
            <span>{alfonzoStatus?.selectedProvider ?? "provider"} / {alfonzoStatus?.selectedModel ?? "model"}</span>
            <span>{pendingApprovals.length} approvals</span>
          </div>
          <div className="floor3d-viewport">
            <div className="floor3d-sky-wall wall-left" />
            <div className="floor3d-sky-wall wall-right" />
            <div className="floor3d-world">
              <div className="floor3d-platform">
                <div className="floor3d-grid" />
                <div className="floor3d-path path-a" />
                <div className="floor3d-path path-b" />
                {stations.map((station) => (
                  <Station3D
                    artifactCount={countStationArtifacts(station, artifacts)}
                    key={station.id}
                    pendingApprovals={pendingApprovals.length}
                    station={station}
                    toolStatus={`${connectedTools.length}/${tools.length || 0}`}
                    onClick={openStation}
                  />
                ))}
                {agents.map((agent) => (
                  <Agent3D
                    agent={agent}
                    key={agent.key}
                    onClick={() => setSelection({ kind: "agent", id: agent.key, label: agent.workspace?.agentName ?? agent.label })}
                  />
                ))}
              </div>
            </div>
          </div>
        </section>

        <section className="floor3d-terminal">
          <div className="floor3d-tabs">
            {(["terminal", "comms", "events", "problems", "approvals"] as const).map((item) => (
              <button className={tab === item ? "active" : ""} key={item} onClick={() => setTab(item)} type="button">
                {item === "comms" ? "AGENT COMMS" : item.toUpperCase()}
              </button>
            ))}
          </div>
          <div className="floor3d-terminal-body">
            <div className="floor3d-log-stream">
              {logs.filter((log) => tab === "terminal" || log.kind === tab).slice(0, 24).map((log) => (
                <div className={`floor3d-log-row severity-${log.severity}`} key={log.id}>
                  <span>{log.time}</span>
                  <i>[{log.label}]</i>
                  <strong>{log.source}</strong>
                  <p>{log.message}</p>
                </div>
              ))}
            </div>
            <aside className="floor3d-selected-card">
              <div className="sams-panel-heading">SELECTION</div>
              <strong>{selectedAgent?.workspace?.agentName ?? selectedStation?.title ?? selection.label}</strong>
              <p>{selectedAgent?.workspace?.currentTaskSummary || selectedStation?.subtitle || selectedAgent?.role || "No active task selected."}</p>
              <div className="sams-progress"><span style={{ width: `${selectedAgent?.workspace?.status === "working" ? 64 : pendingApprovals.length && selection.kind === "station" && selection.id === "approval" ? 82 : 36}%` }} /></div>
              <dl>
                <dt>Status</dt><dd>{selectedAgent?.workspace?.status?.replace(/_/g, " ") ?? autonomousRunState?.status ?? "idle"}</dd>
                <dt>Route</dt><dd>{selectedAgent?.route ? `${selectedAgent.route.selectedProvider}/${selectedAgent.route.selectedModel}` : alfonzoStatus?.selectedProvider ?? "none"}</dd>
                <dt>Artifacts</dt><dd>{artifacts.length}</dd>
              </dl>
            </aside>
          </div>
        </section>
      </main>

      <aside className="floor3d-inspector">
        <InspectorCard title="Workspace Map">
          <div className="floor3d-minimap">
            {agents.map((agent) => <span className={`agent-dot tone-${agent.tone}`} style={{ "--x": `${agent.x}%`, "--y": `${agent.y}%` } as CSSProperties} key={agent.key} />)}
          </div>
          <div className="sams-inspector-metrics">
            <span>Active Agents<strong>{activeAgents.length}/{agents.length}</strong></span>
            <span>Workflows<strong>{activeWorkflows.length}</strong></span>
            <span>Approvals<strong>{pendingApprovals.length}</strong></span>
            <span>Tools<strong>{connectedTools.length}/{blockedTools.length}</strong></span>
          </div>
        </InspectorCard>
        <InspectorCard title="Selected Properties">
          <dl className="sams-property-list">
            <dt>Selected</dt><dd>{selectedAgent?.workspace?.agentName ?? selectedStation?.title ?? selection.label}</dd>
            <dt>Kind</dt><dd>{selection.kind}</dd>
            <dt>Provider</dt><dd>{selectedAgent?.route?.selectedProvider ?? alfonzoStatus?.selectedProvider ?? "unknown"}</dd>
            <dt>Model</dt><dd>{selectedAgent?.route?.selectedModel ?? alfonzoStatus?.selectedModel ?? "unknown"}</dd>
            <dt>Database</dt><dd>{databaseStatus?.databaseConnected ? `schema ${databaseStatus.schemaVersion}` : "unknown"}</dd>
            <dt>Gmail</dt><dd>{mailProviderStatus?.status?.replace(/_/g, " ") ?? "unknown"}</dd>
            <dt>Ollama</dt><dd>{ollamaHealth?.available ? "connected" : "offline"}</dd>
            <dt>OpenAI</dt><dd>{openAIStatus?.status?.replace(/_/g, " ") ?? "unknown"}</dd>
          </dl>
        </InspectorCard>
        <InspectorCard title="Agent Actions">
          <div className="sams-action-list">
            <button onClick={() => onOpenSection("command")} type="button">Open Alfonzo</button>
            <button onClick={() => onOpenSection("agents")} type="button">Agent Hubs</button>
            <button onClick={() => onOpenSection("live")} type="button">Approvals</button>
            <button onClick={() => onOpenSection("tools")} type="button">Tool Vault</button>
          </div>
        </InspectorCard>
        <InspectorCard title="Approval Gate">
          {pendingApprovals[0] ? (
            <div className="floor3d-approval-card">
              <strong>{pendingApprovals[0].approvalType.replace(/_/g, " ")}</strong>
              <p>{pendingApprovals[0].summary || pendingApprovals[0].requestedAction}</p>
              <div>
                <button onClick={() => onApproveGate(pendingApprovals[0].id)} type="button">Approve</button>
                <button onClick={() => onRejectGate(pendingApprovals[0].id)} type="button">Reject</button>
              </div>
            </div>
          ) : (
            <p className="cfv2-muted">No pending approvals.</p>
          )}
        </InspectorCard>
        <InspectorCard title="System Activity">
          <div className="sams-activity-list">
            <p><Sparkles size={13} /> {events[0]?.title ?? "3D floor loaded."}</p>
            <p><Shield size={13} /> {pendingApprovals.length} approval gates pending.</p>
            <p><Database size={13} /> {sourceReadiness.length} source-readiness records.</p>
            <p><Mail size={13} /> Gmail {mailProviderStatus?.status?.replace(/_/g, " ") ?? "unknown"}.</p>
            <p><Terminal size={13} /> Cost today ${(costSummary?.dailyEstimatedUsd ?? 0).toFixed(4)}.</p>
          </div>
        </InspectorCard>
      </aside>
    </section>
  );
}

function Station3D({ station, pendingApprovals, toolStatus, artifactCount, onClick }: { station: StationConfig; pendingApprovals: number; toolStatus: string; artifactCount: number; onClick: (station: StationConfig) => void }) {
  const badge = station.id === "approval" ? `${pendingApprovals} pending` : station.id === "tools" ? `${toolStatus} tools` : `${artifactCount} artifacts`;
  return (
    <button
      className={`floor3d-station station-${station.type} tone-${station.tone}`}
      onClick={() => onClick(station)}
      style={{ "--x": `${station.x}%`, "--y": `${station.y}%`, "--z": station.z } as CSSProperties}
      title={`${station.title}\n${station.subtitle}\n${badge}`}
      type="button"
    >
      <span className="station-shadow" />
      <span className="station-box">
        <StationIcon type={station.type} />
      </span>
      <span className="station-label"><strong>{station.title}</strong><small>{badge}</small></span>
    </button>
  );
}

function StationIcon({ type }: { type: StationConfig["type"] }) {
  if (type === "vault") return <LockKeyhole size={24} />;
  if (type === "core") return <Brain size={24} />;
  if (type === "gate") return <Shield size={24} />;
  if (type === "mail") return <Inbox size={24} />;
  if (type === "studio") return <Boxes size={24} />;
  if (type === "code") return <Code2 size={24} />;
  if (type === "server") return <Database size={24} />;
  return <Layers3 size={24} />;
}

function Agent3D({ agent, onClick }: { agent: SceneAgent; onClick: () => void }) {
  const state = agent.workspace?.status?.replace(/_/g, "-") ?? "idle";
  return (
    <button
      className={`floor3d-agent agent-${agent.key} tone-${agent.tone} state-${state}`}
      onClick={onClick}
      style={{ "--x": `${agent.x}%`, "--y": `${agent.y}%`, "--z": agent.z, "--scale": agent.scale } as CSSProperties}
      title={`${agent.workspace?.agentName ?? agent.label}\n${state}\n${agent.workspace?.currentTaskSummary ?? agent.role}\n${agent.route ? `${agent.route.selectedProvider}/${agent.route.selectedModel}` : "No recent route"}`}
      type="button"
    >
      <span className="agent-ring" />
      <span className="agent-body" />
      <span className="agent-arm left" />
      <span className="agent-arm right" />
      <span className="agent-head" />
      <span className="agent-face"><i /><i /></span>
      <span className="agent-name">{agent.label}</span>
    </button>
  );
}

function InspectorCard({ title, children }: { title: string; children: ReactNode }) {
  return <article className="sams-inspector-card"><div className="sams-panel-heading">{title}</div>{children}</article>;
}

function buildAgents(workspaces: AgentWorkspace[], routeByAgent: Record<string, ModelRouteDecision>): SceneAgent[] {
  const agents: Omit<SceneAgent, "workspace" | "route">[] = [
    { key: "alfonzo", label: "Alfonzo", role: "Boss Agent", tone: "blue", x: 48, y: 51, z: 18, scale: 1.32 },
    { key: "local", label: "Scout", role: "Local Business Scout", tone: "teal", x: 30, y: 38, z: 13, scale: 1 },
    { key: "mail", label: "Mail", role: "Mail/Admin Agent", tone: "amber", x: 67, y: 52, z: 13, scale: 1 },
    { key: "commerce", label: "Commerce", role: "E-Commerce Agent", tone: "purple", x: 77, y: 36, z: 13, scale: 1 },
    { key: "critic", label: "Risk", role: "Critic / Risk Agent", tone: "red", x: 81, y: 70, z: 13, scale: 1 },
    { key: "qa", label: "QA", role: "QA/Test Agent", tone: "teal", x: 34, y: 67, z: 13, scale: 1 },
    { key: "learning", label: "Memory", role: "Learning Memory Agent", tone: "green", x: 51, y: 34, z: 13, scale: 1 },
  ];
  return agents.map((agent) => {
    const workspace = findWorkspace(workspaces, agent.key);
    return { ...agent, workspace, route: workspace ? routeByAgent[workspace.agentName] : undefined };
  });
}

function findWorkspace(workspaces: AgentWorkspace[], key: AgentKey) {
  if (key === "alfonzo") return workspaces.find((workspace) => /alfonzo|boss/i.test(workspace.agentName));
  if (key === "local") return workspaces.find((workspace) => /local business|florida|scout/i.test(workspace.agentName)) ?? workspaces.find((workspace) => /local business/i.test(workspace.division));
  if (key === "mail") return workspaces.find((workspace) => /mail|inbox|admin/i.test(workspace.agentName)) ?? workspaces.find((workspace) => /mail/i.test(workspace.division));
  if (key === "commerce") return workspaces.find((workspace) => /commerce|etsy|shopify|printify/i.test(workspace.agentName)) ?? workspaces.find((workspace) => /commerce/i.test(workspace.division));
  if (key === "critic") return workspaces.find((workspace) => /critic|risk/i.test(workspace.agentName));
  if (key === "qa") return workspaces.find((workspace) => /qa|test/i.test(workspace.agentName));
  return workspaces.find((workspace) => /learning|memory/i.test(workspace.agentName));
}

function latestRouteByAgent(routes: ModelRouteDecision[]) {
  return routes.reduce<Record<string, ModelRouteDecision>>((latest, route) => {
    const current = latest[route.agentName];
    if (!current || String(route.createdAt ?? "") > String(current.createdAt ?? "")) latest[route.agentName] = route;
    return latest;
  }, {});
}

function countStationArtifacts(station: StationConfig, artifacts: { artifactType: string; division: string }[]) {
  if (station.id === "mail") return artifacts.filter((artifact) => artifact.division.includes("Mail") || artifact.artifactType.includes("mail")).length;
  if (station.id === "commerce") return artifacts.filter((artifact) => artifact.division.includes("E-Commerce") || artifact.artifactType.includes("ecommerce")).length;
  if (station.id === "local") return artifacts.filter((artifact) => artifact.division.includes("Local") || artifact.artifactType.includes("website") || artifact.artifactType.includes("outreach")).length;
  return artifacts.length;
}

type LogRow = {
  id: string;
  time: string;
  label: string;
  source: string;
  message: string;
  severity: "info" | "success" | "warning" | "danger";
  kind: FloorTab;
};

function buildLogs(input: { events: AgentWorkspaceEvent[]; approvals: ApprovalGate[]; toolExecutions: ToolExecutionRecord[]; workflowRuns: EndToEndWorkflowRun[] }): LogRow[] {
  return [
    ...input.events.slice(0, 32).map<LogRow>((event) => ({
      id: `event-${event.id}`,
      time: shortTime(event.createdAt),
      label: event.eventType === "completed" ? "SUCCESS" : event.eventType === "failed" || event.eventType === "blocked" ? "ERROR" : event.eventType === "approval_requested" ? "APPROVAL" : "INFO",
      source: event.agentName,
      message: `${event.eventType.replace(/_/g, " ")}: ${event.title}`,
      severity: event.eventType === "completed" ? "success" : event.eventType === "failed" || event.eventType === "blocked" ? "danger" : event.eventType === "approval_requested" ? "warning" : "info",
      kind: event.eventType === "failed" || event.eventType === "blocked" ? "problems" : "events",
    })),
    ...input.approvals.slice(0, 20).map<LogRow>((approval) => ({
      id: `approval-${approval.id}`,
      time: shortTime(approval.createdAt),
      label: "GATE",
      source: approval.requestingAgent || "Approval Gate",
      message: `${approval.status}: ${approval.requestedAction}`,
      severity: approval.status === "pending" ? "warning" : approval.status === "approved" ? "success" : "danger",
      kind: "approvals",
    })),
    ...input.workflowRuns.slice(0, 16).map<LogRow>((run) => ({
      id: `workflow-${run.id}`,
      time: shortTime(run.startedAt),
      label: "FLOW",
      source: run.name,
      message: `${run.status.replace(/_/g, " ")}: ${run.summary || "No summary yet."}`,
      severity: run.status === "completed" ? "success" : run.status === "failed" ? "danger" : run.status === "paused_for_approval" ? "warning" : "info",
      kind: run.status === "failed" ? "problems" : "terminal",
    })),
    ...input.toolExecutions.slice(0, 16).map<LogRow>((tool) => ({
      id: `tool-${tool.id}`,
      time: shortTime(tool.startedAt),
      label: "TOOL",
      source: tool.toolName,
      message: `${tool.status.replace(/_/g, " ")}: ${tool.outputPreview || tool.error || tool.actionType}`,
      severity: tool.status === "completed" ? "success" : tool.status === "approval_required" ? "warning" : "danger",
      kind: tool.status === "completed" ? "terminal" : "problems",
    })),
  ].sort((a, b) => b.time.localeCompare(a.time));
}

function shortTime(value?: string) {
  if (!value) return "--:--";
  return value.slice(11, 16) || value;
}
