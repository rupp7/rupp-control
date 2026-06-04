import {
  Bot,
  Boxes,
  Brain,
  CircleDot,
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

type PrototypeAgentKey = "alfonzo" | "local" | "mail" | "commerce" | "critic" | "qa" | "learning";
type PrototypeTab = "terminal" | "events" | "output" | "spatial" | "agents";

type PrototypeAgent = {
  key: PrototypeAgentKey;
  label: string;
  role: string;
  theme: string;
  x: number;
  y: number;
  scale?: number;
  workspace?: AgentWorkspace;
  route?: ModelRouteDecision;
};

type PrototypeStation = {
  id: string;
  title: string;
  subtitle: string;
  kind: "vault" | "whiteboard" | "kanban" | "desk" | "gate" | "core" | "mail" | "commerce";
  tone: string;
  x: number;
  y: number;
  z?: number;
};

const prototypeStations: PrototypeStation[] = [
  { id: "vault", title: "Vault", subtitle: "Secure Storage", kind: "vault", tone: "blue", x: 18, y: 26, z: 2 },
  { id: "whiteboard", title: "Whiteboard", subtitle: "Ideas & Planning", kind: "whiteboard", tone: "teal", x: 31, y: 30, z: 3 },
  { id: "kanban", title: "Kanban Wall", subtitle: "Work Items — Active", kind: "kanban", tone: "purple", x: 63, y: 24, z: 2 },
  { id: "desk", title: "Desk 01", subtitle: "Active Workspace", kind: "desk", tone: "blue", x: 46, y: 56, z: 8 },
  { id: "gate", title: "Security Gate", subtitle: "Access Control", kind: "gate", tone: "red", x: 75, y: 64, z: 5 },
  { id: "core", title: "Learning Core", subtitle: "Memory", kind: "core", tone: "green", x: 49, y: 28, z: 4 },
  { id: "mail", title: "Mail Desk", subtitle: "Drafts & Review", kind: "mail", tone: "amber", x: 68, y: 47, z: 5 },
  { id: "commerce", title: "E-Commerce Studio", subtitle: "Product Ideas", kind: "commerce", tone: "purple", x: 80, y: 35, z: 3 },
];

const explorerTree = [
  {
    title: "src",
    items: [
      ["folder", "agents", "✓"],
      ["folder", "core", "✓"],
      ["folder", "integrations", "U"],
      ["folder", "spatial", "M"],
      ["folder", "workflows", "✓"],
    ],
  },
  {
    title: "agents",
    items: [
      ["agent", "alfonzo-boss-agent", "●"],
      ["agent", "local-business-scout", "●"],
      ["agent", "mail-admin-agent", "U"],
      ["agent", "ecommerce-agent", "●"],
      ["agent", "critic-risk-agent", "●"],
      ["agent", "qa-test-agent", "●"],
    ],
  },
  {
    title: "workflows",
    items: [
      ["flow", "local-business-service.flow", "M"],
      ["flow", "mail-admin-review.flow", "U"],
      ["flow", "ecommerce-opportunity.flow", "●"],
    ],
  },
  {
    title: "artifacts",
    items: [
      ["artifact", "landing-page-drafts", "●"],
      ["artifact", "outreach-drafts", "●"],
      ["artifact", "inbox-summaries", "U"],
      ["artifact", "ecommerce-listings", "●"],
    ],
  },
  {
    title: "configs",
    items: [
      ["config", "agents.yaml", "✓"],
      ["config", "permissions.yaml", "✓"],
      ["config", "cost-governance.yaml", "M"],
    ],
  },
] as const;

export function CommandFloorPrototype(props: CommandFloorProps & { onUseLiveFloor?: () => void }) {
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
    onSendCommand,
    onOpenSection,
    onUseLiveFloor,
  } = props;
  const [command, setCommand] = useState("");
  const [tab, setTab] = useState<PrototypeTab>("terminal");
  const pendingApprovals = approvalGates.filter((gate) => gate.status === "pending");
  const connectedTools = tools.filter((tool) => ["available", "connected"].includes(tool.status));
  const activeWorkflows = workflowRuns.filter((run) => ["planned", "running", "paused_for_approval"].includes(run.status));
  const routeByAgent = useMemo(() => latestRouteByAgent(routeDecisions), [routeDecisions]);
  const slots = useMemo(() => buildPrototypeAgents(workspaces, routeByAgent), [workspaces, routeByAgent]);
  const activeAgents = slots.filter((agent) => agent.workspace && !["idle", "completed"].includes(agent.workspace.status));
  const logRows = buildPrototypeLogs({ events, approvals: approvalGates, toolExecutions, workflowRuns }).slice(0, 18);
  const selectedAgent = slots[0];
  const usesDemoLayout = workspaces.length === 0 || !slots.some((agent) => agent.workspace);

  function submitCommand(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const value = command.trim();
    if (!value) return;
    setCommand("");
    void onSendCommand?.(value);
  }

  return (
    <section className="sams-shell" aria-label="SAMS prototype command floor">
      <header className="sams-titlebar">
        <div className="sams-window-title">
          <span className="traffic red" />
          <span className="traffic amber" />
          <span className="traffic green" />
          <strong>Mission Control</strong>
          <small>Spatial Agentic Management System</small>
        </div>
        <form className="sams-title-command" onSubmit={submitCommand}>
          <Search size={15} />
          <input value={command} onChange={(event) => setCommand(event.target.value)} placeholder="Command palette — ask Alfonzo, search agents, inspect workflow..." />
          <kbd>⌘ K</kbd>
        </form>
        <div className="sams-title-actions">
          <span className={["connected", "configured", "enabled"].includes(backendHealth.status) ? "sams-live-dot online" : "sams-live-dot"} />
          <button onClick={() => void onSendCommand?.("Run safe operations in live pilot mode.")} type="button"><Play size={14} /> Run</button>
          <button onClick={onRefresh} type="button"><RefreshCw size={14} /></button>
          <button onClick={() => onOpenSection("system")} type="button"><Settings size={14} /></button>
          <span className="sams-account"><UserCircle2 size={20} /></span>
        </div>
      </header>

      <aside className="sams-icon-rail">
        <button className="brand" type="button"><Bot size={22} /></button>
        <button className="active" title="Explorer" type="button"><Folder size={19} /></button>
        <button title="Search" type="button"><Search size={19} /></button>
        <button title="Source Control" onClick={() => onOpenSection("operations")} type="button"><GitBranch size={19} /></button>
        <button title="Spatial CAD" type="button"><Grid2X2 size={19} /></button>
        <button title="Extensions" onClick={() => onOpenSection("tools")} type="button"><Boxes size={19} /></button>
        <button title="Agents" onClick={() => onOpenSection("agents")} type="button"><Bot size={19} /></button>
        <button title="Settings" onClick={() => onOpenSection("system")} type="button"><Settings size={19} /></button>
        <div className="sams-rail-agent"><Bot size={20} /><span className="sams-live-dot online" /></div>
      </aside>

      <aside className="sams-explorer">
        <div className="sams-panel-heading">EXPLORER</div>
        <div className="sams-tree-root">▾ MISSION-CONTROL</div>
        {explorerTree.map((section) => (
          <div className="sams-tree-section" key={section.title}>
            <button type="button">▾ {section.title}</button>
            {section.items.map(([kind, name, marker]) => (
              <div className={`sams-tree-row kind-${kind} ${name.includes("spatial") ? "active" : ""}`} key={name}>
                <TreeIcon kind={kind} />
                <strong>{name}</strong>
                <span>{marker}</span>
              </div>
            ))}
          </div>
        ))}
        <button className="sams-live-floor-link" onClick={onUseLiveFloor} type="button">Live Command Floor</button>
      </aside>

      <main className="sams-main">
        <div className="sams-canvas-toolbar">
          <span className="sams-breadcrumb">spatial / command-floor.prototype</span>
          {usesDemoLayout ? <span className="sams-prototype-badge">Prototype Layout</span> : <span className="sams-prototype-badge live">Live Workspace Data</span>}
          <span>{executionSettings?.mode?.replace(/_/g, " ") ?? "mode unknown"}</span>
          <span>{alfonzoStatus?.selectedProvider ?? "provider"} / {alfonzoStatus?.selectedModel ?? "model"}</span>
        </div>

        <section className="sams-scene-card">
          <div className="sams-wall-panel panel-left" />
          <div className="sams-wall-panel panel-right" />
          <div className="sams-connector connector-a" />
          <div className="sams-connector connector-b" />
          <div className="sams-floor-plane">
            <div className="sams-floor-grid" />
            <span className="sams-anchor a" />
            <span className="sams-anchor b" />
            <span className="sams-anchor c" />
            <span className="sams-anchor d" />
            {prototypeStations.map((station) => (
              <StationObject station={station} key={station.id} />
            ))}
            {slots.map((agent) => (
              <PrototypeAgentAvatar agent={agent} key={agent.key} />
            ))}
            <FloatingCallout
              className="callout-selected"
              tone="blue"
              title="Selected Agent"
              subtitle={`${selectedAgent.workspace?.agentName ?? "Alfonzo"} — ${selectedAgent.workspace?.status?.replace(/_/g, " ") ?? "idle"}`}
            />
            <FloatingCallout
              className="callout-approval"
              tone={pendingApprovals.length ? "amber" : "green"}
              title="Approval Count"
              subtitle={`${pendingApprovals.length} pending gates`}
            />
          </div>
        </section>

        <section className="sams-terminal">
          <div className="sams-terminal-tabs">
            {(["terminal", "events", "output", "spatial", "agents"] as const).map((item) => (
              <button className={tab === item ? "active" : ""} onClick={() => setTab(item)} type="button" key={item}>
                {item === "spatial" ? "SPATIAL LOGS" : item === "agents" ? "AGENT LOGS" : item.toUpperCase()}
              </button>
            ))}
          </div>
          <div className="sams-terminal-body">
            <div className="sams-log-stream">
              {logRows.map((row) => (
                <div className={`sams-log-row severity-${row.severity}`} key={row.id}>
                  <span>{row.time}</span>
                  <i>[{row.label}]</i>
                  <strong>{row.source}</strong>
                  <p>{row.message}</p>
                </div>
              ))}
              {!logRows.length ? (
                <div className="sams-log-row severity-info">
                  <span>--:--</span>
                  <i>[IDLE]</i>
                  <strong>system</strong>
                  <p>No live events yet. Static prototype layout is ready for visual review.</p>
                </div>
              ) : null}
            </div>
            <aside className="sams-task-detail">
              <div className="sams-panel-heading">SELECTED TASK</div>
              <strong>{selectedAgent.workspace?.currentTaskSummary || "Command floor visual prototype"}</strong>
              <p>Branch / workflow: {activeWorkflows[0]?.name ?? autonomousRunState?.status ?? "idle"}</p>
              <div className="sams-progress"><span style={{ width: `${activeWorkflows.length ? 68 : 32}%` }} /></div>
              <dl>
                <dt>Status</dt><dd>{selectedAgent.workspace?.status?.replace(/_/g, " ") ?? "prototype idle"}</dd>
                <dt>Provider</dt><dd>{selectedAgent.route ? `${selectedAgent.route.selectedProvider}/${selectedAgent.route.selectedModel}` : "no recent route"}</dd>
                <dt>Artifacts</dt><dd>{artifacts.length}</dd>
              </dl>
            </aside>
          </div>
        </section>
      </main>

      <aside className="sams-inspector">
        <InspectorCard title="Workspace Map">
          <div className="sams-mini-map">
            {slots.map((agent) => <span className={`agent-dot tone-${agent.theme}`} style={{ "--x": `${agent.x}%`, "--y": `${agent.y}%` } as CSSProperties} key={agent.key} />)}
          </div>
          <div className="sams-inspector-metrics">
            <span>Agents Active<strong>{activeAgents.length || 0}</strong></span>
            <span>Approvals<strong>{pendingApprovals.length}</strong></span>
            <span>OpenAI<strong>{openAIStatus?.status?.replace(/_/g, " ") ?? "unknown"}</strong></span>
            <span>Gmail<strong>{mailProviderStatus?.status?.replace(/_/g, " ") ?? "unknown"}</strong></span>
          </div>
        </InspectorCard>

        <InspectorCard title="Primitive Properties">
          <dl className="sams-property-list">
            <dt>Selected</dt><dd>Alfonzo Command Desk</dd>
            <dt>Status</dt><dd>{alfonzoStatus?.fallbackActive ? "emergency fallback" : alfonzoStatus?.selectedProvider ? "live routed" : "idle"}</dd>
            <dt>Assigned Agent</dt><dd>{selectedAgent.workspace?.agentName ?? "Alfonzo — Boss Agent"}</dd>
            <dt>Provider</dt><dd>{alfonzoStatus?.selectedProvider ?? "unknown"}</dd>
            <dt>Model</dt><dd>{alfonzoStatus?.selectedModel ?? "unknown"}</dd>
            <dt>Position</dt><dd>x:46 y:56 z:8</dd>
            <dt>Approval State</dt><dd>{pendingApprovals.length ? `${pendingApprovals.length} pending` : "clear"}</dd>
          </dl>
        </InspectorCard>

        <InspectorCard title="AI Assistant">
          <div className="sams-assistant-input">Ask Alfonzo about this workspace…</div>
          <div className="sams-action-list">
            <button onClick={() => void onSendCommand?.("Generate a concise operating plan from the current workspace.")} type="button">Generate Plan</button>
            <button onClick={() => void onSendCommand?.("Summarize recent agent work.")} type="button">Summarize Work</button>
            <button onClick={() => void onSendCommand?.("Create safe local tasks only.")} type="button">Create Tasks</button>
            <button onClick={() => onOpenSection("live")} type="button">Review Approvals</button>
            <button onClick={() => onOpenSection("agents")} type="button">Link Artifact</button>
          </div>
        </InspectorCard>

        <InspectorCard title="Activity">
          <div className="sams-activity-list">
            <p><Sparkles size={13} /> {events[0]?.title ?? "Prototype layout ready for visual review."}</p>
            <p><Shield size={13} /> {pendingApprovals.length} pending approval gates.</p>
            <p><Database size={13} /> Database {databaseStatus?.databaseConnected ? `schema ${databaseStatus.schemaVersion}` : "status unknown"}.</p>
            <p><CircleDot size={13} /> {connectedTools.length} tools connected or available.</p>
            <p><Brain size={13} /> {sourceReadiness.length} readiness records.</p>
            <p><Mail size={13} /> Gmail {mailProviderStatus?.status?.replace(/_/g, " ") ?? "unknown"}.</p>
            <p><CircleDot size={13} /> Ollama {ollamaHealth?.available ? "connected" : "offline"}.</p>
            <p><CircleDot size={13} /> Cost today ${(costSummary?.dailyEstimatedUsd ?? 0).toFixed(4)}.</p>
          </div>
        </InspectorCard>
      </aside>
    </section>
  );
}

function StationObject({ station }: { station: PrototypeStation }) {
  return (
    <div className={`sams-station station-${station.kind} tone-${station.tone}`} style={{ "--x": `${station.x}%`, "--y": `${station.y}%`, "--z": station.z ?? 1 } as CSSProperties}>
      <div className="station-base" />
      <div className="station-body">
        <StationGlyph kind={station.kind} />
      </div>
      <FloatingCallout title={station.title} subtitle={station.subtitle} tone={station.tone} />
    </div>
  );
}

function StationGlyph({ kind }: { kind: PrototypeStation["kind"] }) {
  if (kind === "vault") return <LockKeyhole size={24} />;
  if (kind === "whiteboard") return <Layers3 size={25} />;
  if (kind === "kanban") return <Grid2X2 size={24} />;
  if (kind === "gate") return <Shield size={25} />;
  if (kind === "core") return <Brain size={24} />;
  if (kind === "mail") return <Inbox size={24} />;
  if (kind === "commerce") return <Boxes size={24} />;
  return <Code2 size={24} />;
}

function PrototypeAgentAvatar({ agent }: { agent: PrototypeAgent }) {
  const status = agent.workspace?.status?.replace(/_/g, "-") ?? "idle";
  return (
    <button
      className={`sams-agent sams-agent-${agent.key} tone-${agent.theme} state-${status}`}
      style={{ "--x": `${agent.x}%`, "--y": `${agent.y}%`, "--scale": agent.scale ?? 1 } as CSSProperties}
      title={`${agent.workspace?.agentName ?? agent.label}\n${agent.workspace?.status?.replace(/_/g, " ") ?? "prototype idle"}\n${agent.workspace?.currentTaskSummary ?? agent.role}`}
      type="button"
    >
      <span className="agent-base-ring" />
      <span className="agent-body" />
      <span className="agent-arm left" />
      <span className="agent-arm right" />
      <span className="agent-head" />
      <span className="agent-face"><i /><i /></span>
      <span className="agent-label">{agent.label}</span>
    </button>
  );
}

function FloatingCallout({ title, subtitle, tone, className = "" }: { title: string; subtitle: string; tone: string; className?: string }) {
  return (
    <div className={`sams-callout tone-${tone} ${className}`}>
      <span />
      <div>
        <strong>{title}</strong>
        <small>{subtitle}</small>
      </div>
    </div>
  );
}

function TreeIcon({ kind }: { kind: string }) {
  if (kind === "folder") return <Folder size={14} />;
  if (kind === "flow") return <GitBranch size={14} />;
  if (kind === "artifact") return <Layers3 size={14} />;
  if (kind === "config") return <Settings size={14} />;
  return <Bot size={14} />;
}

function InspectorCard({ title, children }: { title: string; children: ReactNode }) {
  return (
    <article className="sams-inspector-card">
      <div className="sams-panel-heading">{title}</div>
      {children}
    </article>
  );
}

function buildPrototypeAgents(workspaces: AgentWorkspace[], routeByAgent: Record<string, ModelRouteDecision>): PrototypeAgent[] {
  const agents: Omit<PrototypeAgent, "workspace" | "route">[] = [
    { key: "alfonzo", label: "Alfonzo", role: "Boss Agent", theme: "blue", x: 46, y: 53, scale: 1.18 },
    { key: "local", label: "Scout", role: "Local Business Scout", theme: "green", x: 32, y: 39 },
    { key: "mail", label: "Mail", role: "Mail/Admin Agent", theme: "amber", x: 68, y: 53 },
    { key: "commerce", label: "Commerce", role: "E-Commerce Agent", theme: "purple", x: 75, y: 35 },
    { key: "critic", label: "Risk", role: "Critic / Risk Agent", theme: "red", x: 79, y: 68 },
    { key: "qa", label: "QA", role: "QA/Test Agent", theme: "teal", x: 40, y: 68 },
    { key: "learning", label: "Memory", role: "Learning Agent", theme: "green", x: 51, y: 34 },
  ];
  return agents.map((agent) => {
    const workspace = findWorkspace(workspaces, agent.key);
    return { ...agent, workspace, route: workspace ? routeByAgent[workspace.agentName] : undefined };
  });
}

function findWorkspace(workspaces: AgentWorkspace[], key: PrototypeAgentKey) {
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

type PrototypeLog = {
  id: string;
  time: string;
  label: "INFO" | "SUCCESS" | "WARN" | "IDLE";
  source: string;
  message: string;
  severity: "info" | "success" | "warn";
};

function buildPrototypeLogs(input: {
  events: AgentWorkspaceEvent[];
  approvals: ApprovalGate[];
  toolExecutions: ToolExecutionRecord[];
  workflowRuns: EndToEndWorkflowRun[];
}): PrototypeLog[] {
  return [
    ...input.events.slice(0, 10).map<PrototypeLog>((event) => ({
      id: `event-${event.id}`,
      time: shortTime(event.createdAt),
      label: event.eventType === "completed" ? "SUCCESS" : event.eventType === "blocked" || event.eventType === "approval_requested" ? "WARN" : "INFO",
      source: event.agentName,
      message: `${event.eventType.replace(/_/g, " ")} — ${event.title}`,
      severity: event.eventType === "completed" ? "success" : event.eventType === "blocked" || event.eventType === "approval_requested" ? "warn" : "info",
    })),
    ...input.approvals.slice(0, 6).map<PrototypeLog>((approval) => ({
      id: `approval-${approval.id}`,
      time: shortTime(approval.createdAt),
      label: approval.status === "pending" ? "WARN" : "INFO",
      source: approval.requestingAgent || "Approval Gate",
      message: `${approval.status} approval — ${approval.requestedAction}`,
      severity: approval.status === "pending" ? "warn" : "info",
    })),
    ...input.workflowRuns.slice(0, 5).map<PrototypeLog>((run) => ({
      id: `workflow-${run.id}`,
      time: shortTime(run.startedAt),
      label: run.status === "completed" ? "SUCCESS" : "INFO",
      source: run.name,
      message: `workflow ${run.status.replace(/_/g, " ")} — ${run.summary || "no summary yet"}`,
      severity: run.status === "completed" ? "success" : "info",
    })),
    ...input.toolExecutions.slice(0, 5).map<PrototypeLog>((tool) => ({
      id: `tool-${tool.id}`,
      time: shortTime(tool.startedAt),
      label: tool.status === "completed" ? "SUCCESS" : "WARN",
      source: tool.toolName,
      message: `${tool.actionType} — ${tool.outputPreview || tool.status}`,
      severity: tool.status === "completed" ? "success" : "warn",
    })),
  ].sort((a, b) => b.time.localeCompare(a.time));
}

function shortTime(value?: string) {
  if (!value) return "--:--";
  return value.slice(11, 16) || value;
}
