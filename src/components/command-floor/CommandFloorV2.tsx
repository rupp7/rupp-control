import {
  Bot,
  CheckCircle2,
  CircleDot,
  FolderTree,
  GitBranch,
  Play,
  RefreshCw,
  Search,
  Settings,
  Shield,
  Square,
  Terminal,
  Wrench,
  XCircle,
} from "lucide-react";
import { useMemo, useState } from "react";
import type { CSSProperties, FormEvent } from "react";
import type {
  AgentArtifact,
  AgentWorkspace,
  AgentWorkspaceEvent,
  ApprovalGate,
  EndToEndWorkflowRun,
  ModelRouteDecision,
  ToolDefinition,
  ToolExecutionRecord,
} from "../../types/mission";
import { AgentCommunicationsCenter } from "../communications/AgentCommunicationsCenter";
import type { CommandFloorProps } from "./CommandFloor";

type BottomTab = "terminal" | "comms" | "events" | "problems" | "approvals";

type RoomStation = {
  id: string;
  title: string;
  subtitle: string;
  kind: "desk" | "lab" | "vault" | "core" | "gate" | "board";
  x: number;
  y: number;
  agentKey?: AgentKey;
  accent: string;
};

type AgentKey = "alfonzo" | "local" | "mail" | "commerce" | "critic" | "qa" | "learning" | "builder";

const stations: RoomStation[] = [
  { id: "alfonzo", title: "Alfonzo Command", subtitle: "central desk", kind: "desk", x: 47, y: 62, agentKey: "alfonzo", accent: "blue" },
  { id: "local", title: "Local Business Lab", subtitle: "lead pipeline", kind: "lab", x: 24, y: 42, agentKey: "local", accent: "teal" },
  { id: "mail", title: "Mail/Admin Desk", subtitle: "inbox drafts", kind: "desk", x: 70, y: 42, agentKey: "mail", accent: "amber" },
  { id: "commerce", title: "E-Commerce Studio", subtitle: "draft products", kind: "board", x: 76, y: 23, agentKey: "commerce", accent: "purple" },
  { id: "tools", title: "Tool Vault", subtitle: "permissions", kind: "vault", x: 21, y: 23, accent: "blue" },
  { id: "learning", title: "Learning Core", subtitle: "insights", kind: "core", x: 50, y: 24, agentKey: "learning", accent: "green" },
  { id: "approval", title: "Approval Gate", subtitle: "risk checkpoint", kind: "gate", x: 76, y: 72, agentKey: "critic", accent: "red" },
  { id: "system", title: "System/Data Core", subtitle: "sqlite memory", kind: "core", x: 58, y: 78, accent: "teal" },
  { id: "builder", title: "Builder/Code Bay", subtitle: "QA + local assets", kind: "lab", x: 29, y: 74, agentKey: "qa", accent: "blue" },
];

const explorerSections = [
  {
    title: "agents",
    items: [
      { icon: "🤖", name: "alfonzo-boss-agent", agentKey: "alfonzo" as AgentKey },
      { icon: "🌴", name: "local-business-scout", agentKey: "local" as AgentKey },
      { icon: "✉", name: "mail-admin-agent", agentKey: "mail" as AgentKey },
      { icon: "🛒", name: "ecommerce-agent", agentKey: "commerce" as AgentKey },
      { icon: "⚠", name: "critic-risk-agent", agentKey: "critic" as AgentKey },
      { icon: "✓", name: "qa-test-agent", agentKey: "qa" as AgentKey },
    ],
  },
  {
    title: "workflows",
    items: [
      { icon: "◇", name: "local-business-service.flow", workflow: "Local Business" },
      { icon: "◇", name: "mail-admin-review.flow", workflow: "Mail / Admin" },
      { icon: "◇", name: "ecommerce-opportunity.flow", workflow: "E-Commerce" },
    ],
  },
  {
    title: "providers",
    items: [
      { icon: "●", name: "openai.env", provider: "openai" },
      { icon: "●", name: "ollama.local", provider: "ollama" },
      { icon: "●", name: "gmail.oauth", provider: "gmail" },
    ],
  },
  {
    title: "artifacts",
    items: [
      { icon: "▣", name: "landing-page-drafts", artifactType: "landing_page_draft" },
      { icon: "▣", name: "outreach-drafts", artifactType: "outreach_draft" },
      { icon: "▣", name: "inbox-summaries", artifactType: "inbox_summary" },
      { icon: "▣", name: "ecommerce-listings", artifactType: "ecommerce_listing_draft" },
    ],
  },
  {
    title: "configs",
    items: [
      { icon: "⚙", name: "agents.yaml" },
      { icon: "⚙", name: "permissions.yaml" },
      { icon: "⚙", name: "cost-governance.yaml" },
    ],
  },
];

export function CommandFloorV2(props: CommandFloorProps & { onUseClassic?: () => void }) {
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
    executionStatus,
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
    onUseClassic,
  } = props;
  const [bottomTab, setBottomTab] = useState<BottomTab>("terminal");
  const [selectedAgent, setSelectedAgent] = useState<AgentWorkspace | undefined>(() => findAgent(workspaces, "alfonzo"));
  const [command, setCommand] = useState("");

  const pendingApprovals = approvalGates.filter((gate) => gate.status === "pending");
  const activeAgents = workspaces.filter((workspace) => !["idle", "completed"].includes(workspace.status));
  const connectedTools = tools.filter((tool) => ["available", "connected"].includes(tool.status));
  const blockedTools = tools.filter((tool) => ["disabled", "not_configured", "disconnected", "error"].includes(tool.status));
  const routeByAgent = useMemo(() => latestRouteByAgent(routeDecisions), [routeDecisions]);
  const agentSlots = useMemo(() => buildAgentSlots(workspaces), [workspaces]);
  const terminalRows = buildTerminalRows({ events, toolExecutions, approvals: approvalGates, workflowRuns, routeDecisions });

  function submitCommand(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const value = command.trim();
    if (!value) return;
    setCommand("");
    void onSendCommand?.(value);
  }

  return (
    <section className="cfv2-shell" aria-label="Sims IDE Explorer Command Floor">
      <aside className="cfv2-icon-rail" aria-label="IDE navigation rail">
        <button className="cfv2-rail-logo" title="Mission Control" type="button"><Bot size={20} /></button>
        <button className="active" title="Explorer" type="button"><FolderTree size={19} /></button>
        <button title="Search" type="button"><Search size={18} /></button>
        <button title="Workflows" onClick={() => onOpenSection("operations")} type="button"><GitBranch size={18} /></button>
        <button title="Agents" onClick={() => onOpenSection("agents")} type="button"><Bot size={18} /></button>
        <button title="Tools" onClick={() => onOpenSection("tools")} type="button"><Wrench size={18} /></button>
        <button title="Settings" onClick={() => onOpenSection("system")} type="button"><Settings size={18} /></button>
        <span className={["connected", "configured", "enabled"].includes(backendHealth.status) ? "cfv2-online-dot online" : "cfv2-online-dot"} title={`Backend ${backendHealth.status}`} />
      </aside>

      <aside className="cfv2-explorer" aria-label="Mission Control explorer">
        <div className="cfv2-explorer-title">MISSION-CONTROL</div>
        {explorerSections.map((section) => (
          <div className="cfv2-tree-section" key={section.title}>
            <button type="button">▾ {section.title}</button>
            <div className="cfv2-tree-items">
              {section.items.map((item) => (
                <div className="cfv2-tree-row" key={item.name}>
                  <span>{item.icon}</span>
                  <strong>{item.name}</strong>
                  <i className={`cfv2-tree-status ${treeStatusClass(item, { agentSlots, workflowRuns, artifacts, openAIStatus, ollamaHealth, mailProviderStatus })}`} />
                </div>
              ))}
            </div>
          </div>
        ))}
        <button className="cfv2-classic-link" onClick={onUseClassic} type="button">Classic Command Floor</button>
      </aside>

      <main className="cfv2-main">
        <header className="cfv2-topbar">
          <form className="cfv2-command-pill" onSubmit={submitCommand}>
            <Search size={16} />
            <input placeholder="Type a command or search..." value={command} onChange={(event) => setCommand(event.target.value)} />
            <kbd>⌘ K</kbd>
          </form>
          <div className="cfv2-quick-actions">
            <button onClick={() => void onSendCommand?.("Run safe operations.")} type="button"><Play size={14} /> Run</button>
            <button onClick={() => onOpenSection("live")} type="button"><Square size={13} /> Pause</button>
            <button onClick={() => onOpenSection("live")} type="button"><Shield size={14} /> Approvals</button>
            <button onClick={onRefresh} type="button"><RefreshCw size={14} /> Refresh</button>
          </div>
        </header>

        <section className="cfv2-room-card">
          <div className="cfv2-room-wall wall-left" />
          <div className="cfv2-room-wall wall-right" />
          <div className="cfv2-room-floor">
            <div className="cfv2-floor-grid" />
            {stations.map((station) => {
              const workspace = station.agentKey ? agentSlots[station.agentKey] : undefined;
              return (
                <div className={`cfv2-station station-${station.kind} accent-${station.accent}`} key={station.id} style={{ "--x": `${station.x}%`, "--y": `${station.y}%` } as CSSProperties}>
                  <span className="station-shadow" />
                  <span className="station-top" />
                  <span className="station-face" />
                  <FloatingLabel
                    title={station.title}
                    subtitle={stationSubtitle(station, { pendingApprovals, connectedTools, blockedTools, mailProviderStatus, databaseStatus, workflowRuns, alfonzoStatus })}
                    tone={station.accent}
                  />
                  {workspace ? (
                    <AgentWorker
                      workspace={workspace}
                      route={routeByAgent[workspace.agentName]}
                      station={station}
                      onSelect={setSelectedAgent}
                    />
                  ) : station.agentKey ? (
                    <div className={`cfv2-agent avatar-missing avatar-${station.agentKey}`}>
                      <span className="agent-head" />
                      <span className="agent-body" />
                    </div>
                  ) : null}
                </div>
              );
            })}
            <div className="cfv2-kanban-wall">
              <span>Kanban Wall</span>
              <strong>{workflowRuns.filter((run) => ["planned", "running", "paused_for_approval"].includes(run.status)).length} work items</strong>
            </div>
          </div>
        </section>
      </main>

      <aside className="cfv2-right-rail">
        <SystemOverviewCard
          totalAgents={workspaces.length}
          activeAgents={activeAgents.length}
          pendingApprovals={pendingApprovals.length}
          openAIStatus={openAIStatus?.status ?? "unknown"}
          gmailStatus={mailProviderStatus?.status ?? "unknown"}
          databaseStatus={databaseStatus?.databaseConnected ? `schema ${databaseStatus.schemaVersion}` : "unknown"}
          costToday={costSummary?.dailyEstimatedUsd ?? 0}
        />
        <MiniApprovalQueue approvals={pendingApprovals} onApprove={onApproveGate} onReject={onRejectGate} onOpen={() => onOpenSection("live")} />
        <MiniCard title="Source Readiness" value={`${sourceReadiness.filter((source) => source.connectedTools.length || source.realRecordsCount).length}/${sourceReadiness.length || 0}`} detail="real-source divisions" />
        <MiniCard title="Cost / Budget" value={`$${(costSummary?.dailyEstimatedUsd ?? 0).toFixed(4)}`} detail={`remaining $${(costSummary?.dailyRemainingUsd ?? 0).toFixed(2)}`} />
      </aside>

      <section className="cfv2-bottom-panel">
        <div className="cfv2-bottom-tabs">
          {(["terminal", "comms", "events", "problems", "approvals"] as const).map((tab) => (
            <button className={bottomTab === tab ? "active" : ""} key={tab} onClick={() => setBottomTab(tab)} type="button">
              {tab === "comms" ? "Agent Comms" : tab}
            </button>
          ))}
        </div>
        <div className="cfv2-bottom-content">
          <div className="cfv2-terminal-area">
            {bottomTab === "comms" ? (
              <AgentCommunicationsCenter
                workspaces={workspaces}
                events={events}
                artifacts={artifacts}
                workflowRuns={workflowRuns}
                approvalGates={approvalGates}
                toolExecutions={toolExecutions}
                selectedAgentName={selectedAgent?.agentName}
                onApproveGate={onApproveGate}
                onRejectGate={onRejectGate}
                onSendToAlfonzo={onSendCommand}
                onSelectAgent={setSelectedAgent}
                onOpenApprovals={() => onOpenSection("live")}
              />
            ) : (
              <TerminalRows tab={bottomTab} rows={terminalRows} />
            )}
          </div>
          <SelectedAgentPanel agent={selectedAgent} route={selectedAgent ? routeByAgent[selectedAgent.agentName] : undefined} autonomousRunState={autonomousRunState?.status ?? "idle"} mode={executionSettings?.mode ?? executionStatus?.currentMode ?? "unknown"} />
        </div>
      </section>
    </section>
  );
}

function AgentWorker({ workspace, route, station, onSelect }: { workspace: AgentWorkspace; route?: ModelRouteDecision; station: RoomStation; onSelect: (workspace: AgentWorkspace) => void }) {
  return (
    <button
      className={`cfv2-agent agent-${station.agentKey} state-${workspace.status.replace(/_/g, "-")}`}
      onClick={() => onSelect(workspace)}
      title={`${workspace.agentName}\n${workspace.status.replace(/_/g, " ")}\n${workspace.currentTaskSummary || "No active task"}\n${route ? `${route.selectedProvider}/${route.selectedModel}` : "No recent route"}`}
      type="button"
    >
      <span className="agent-status-ring" />
      <span className="agent-head" />
      <span className="agent-face" />
      <span className="agent-body" />
      <span className="agent-shadow" />
    </button>
  );
}

function FloatingLabel({ title, subtitle, tone }: { title: string; subtitle: string; tone: string }) {
  return (
    <div className={`cfv2-floating-label tone-${tone}`}>
      <span />
      <div>
        <strong>{title}</strong>
        <small>{subtitle}</small>
      </div>
    </div>
  );
}

function SystemOverviewCard({ totalAgents, activeAgents, pendingApprovals, openAIStatus, gmailStatus, databaseStatus, costToday }: { totalAgents: number; activeAgents: number; pendingApprovals: number; openAIStatus: string; gmailStatus: string; databaseStatus: string; costToday: number }) {
  return (
    <article className="cfv2-overview-card">
      <div className="cfv2-card-title"><strong>System Overview</strong><CircleDot size={14} /></div>
      <div className="cfv2-minimap">
        <span className="node node-a" />
        <span className="node node-b" />
        <span className="node node-c" />
        <span className="node node-d" />
      </div>
      <div className="cfv2-metric-grid">
        <span>Agents<strong>{activeAgents}/{totalAgents}</strong></span>
        <span>Approvals<strong>{pendingApprovals}</strong></span>
        <span>OpenAI<strong>{openAIStatus.replace(/_/g, " ")}</strong></span>
        <span>Gmail<strong>{gmailStatus.replace(/_/g, " ")}</strong></span>
        <span>Database<strong>{databaseStatus}</strong></span>
        <span>Cost today<strong>${costToday.toFixed(4)}</strong></span>
      </div>
      <div className="cfv2-zoom-line"><span style={{ width: "68%" }} /> <small>zoom 68%</small></div>
    </article>
  );
}

function MiniApprovalQueue({ approvals, onApprove, onReject, onOpen }: { approvals: ApprovalGate[]; onApprove: (id: string) => void; onReject: (id: string) => void; onOpen: () => void }) {
  return (
    <article className="cfv2-mini-card">
      <div className="cfv2-card-title"><strong>Approval Queue</strong><button onClick={onOpen} type="button">Open</button></div>
      {approvals.slice(0, 2).map((approval) => (
        <div className={`cfv2-approval-mini risk-${approval.riskLevel}`} key={approval.id}>
          <strong>{approval.approvalType.replace(/_/g, " ")}</strong>
          <p>{approval.summary || approval.requestedAction}</p>
          <div>
            <button onClick={() => onApprove(approval.id)} type="button"><CheckCircle2 size={13} /> Approve</button>
            <button onClick={() => onReject(approval.id)} type="button"><XCircle size={13} /> Reject</button>
          </div>
        </div>
      ))}
      {!approvals.length ? <p className="cfv2-muted">No pending approval gates.</p> : null}
    </article>
  );
}

function MiniCard({ title, value, detail }: { title: string; value: string; detail: string }) {
  return (
    <article className="cfv2-mini-card">
      <strong>{title}</strong>
      <span>{value}</span>
      <p>{detail}</p>
    </article>
  );
}

type TerminalRow = {
  id: string;
  time: string;
  source: string;
  message: string;
  severity: "info" | "success" | "warning" | "danger";
  kind: BottomTab;
};

function TerminalRows({ tab, rows }: { tab: BottomTab; rows: TerminalRow[] }) {
  const filtered = rows.filter((row) => tab === "terminal" || row.kind === tab).slice(0, 50);
  return (
    <div className="cfv2-terminal-rows">
      {filtered.map((row) => (
        <div className={`cfv2-terminal-row severity-${row.severity}`} key={row.id}>
          <span>{row.time}</span>
          <i />
          <strong>{row.source}</strong>
          <p>{row.message}</p>
        </div>
      ))}
      {!filtered.length ? (
        <div className="cfv2-terminal-row">
          <span>--:--</span>
          <i />
          <strong>system</strong>
          <p>No records for this tab yet.</p>
        </div>
      ) : null}
    </div>
  );
}

function SelectedAgentPanel({ agent, route, autonomousRunState, mode }: { agent?: AgentWorkspace; route?: ModelRouteDecision; autonomousRunState: string; mode: string }) {
  return (
    <aside className="cfv2-selected-agent">
      <div className="cfv2-card-title"><strong>Selected Agent</strong><Terminal size={14} /></div>
      {agent ? (
        <>
          <h4>{agent.agentName}</h4>
          <p>{agent.currentTaskSummary || agent.role || "No active task."}</p>
          <div className="cfv2-progress"><span style={{ width: `${agent.status === "completed" ? 100 : agent.status === "working" ? 58 : agent.status === "needs_approval" ? 78 : 22}%` }} /></div>
          <dl>
            <dt>Status</dt><dd>{agent.status.replace(/_/g, " ")}</dd>
            <dt>Workflow</dt><dd>{autonomousRunState}</dd>
            <dt>Mode</dt><dd>{mode.replace(/_/g, " ")}</dd>
            <dt>Provider</dt><dd>{route ? `${route.selectedProvider}/${route.selectedModel}` : "no recent route"}</dd>
          </dl>
        </>
      ) : <p className="cfv2-muted">Select an agent worker in the room.</p>}
    </aside>
  );
}

function buildAgentSlots(workspaces: AgentWorkspace[]): Record<AgentKey, AgentWorkspace | undefined> {
  return {
    alfonzo: findAgent(workspaces, "alfonzo"),
    local: workspaces.find((agent) => /local business scout|florida local business scout/i.test(agent.agentName)) ?? findDivision(workspaces, "Local Business"),
    mail: workspaces.find((agent) => /mail|inbox|admin/i.test(agent.agentName)) ?? findDivision(workspaces, "Mail"),
    commerce: workspaces.find((agent) => /commerce|etsy|shopify|printify/i.test(agent.agentName)) ?? findDivision(workspaces, "E-Commerce"),
    critic: workspaces.find((agent) => /critic|risk/i.test(agent.agentName)),
    qa: workspaces.find((agent) => /qa|test/i.test(agent.agentName)),
    learning: workspaces.find((agent) => /learning|memory/i.test(agent.agentName)) ?? findDivision(workspaces, "Memory"),
    builder: workspaces.find((agent) => /builder|code/i.test(agent.agentName)) ?? findDivision(workspaces, "Builder"),
  };
}

function findAgent(workspaces: AgentWorkspace[], needle: string) {
  return workspaces.find((workspace) => workspace.agentName.toLowerCase().includes(needle.toLowerCase()));
}

function findDivision(workspaces: AgentWorkspace[], needle: string) {
  return workspaces.find((workspace) => workspace.division.toLowerCase().includes(needle.toLowerCase()));
}

function latestRouteByAgent(routes: ModelRouteDecision[]) {
  return routes.reduce<Record<string, ModelRouteDecision>>((latest, route) => {
    const current = latest[route.agentName];
    if (!current || String(route.createdAt ?? "") > String(current.createdAt ?? "")) latest[route.agentName] = route;
    return latest;
  }, {});
}

function treeStatusClass(item: Record<string, unknown>, input: {
  agentSlots: Record<AgentKey, AgentWorkspace | undefined>;
  workflowRuns: EndToEndWorkflowRun[];
  artifacts: AgentArtifact[];
  openAIStatus?: { status: string };
  ollamaHealth?: { available: boolean };
  mailProviderStatus?: { status: string };
}) {
  if (item.agentKey) {
    const agent = input.agentSlots[item.agentKey as AgentKey];
    if (!agent) return "missing";
    if (["blocked", "failed"].includes(agent.status)) return "blocked";
    if (agent.status === "needs_approval") return "approval";
    if (agent.status === "working" || agent.status === "queued") return "active";
    return "ok";
  }
  if (item.workflow) return input.workflowRuns.some((run) => run.division === item.workflow && ["planned", "running", "paused_for_approval"].includes(run.status)) ? "active" : "ok";
  if (item.artifactType) return input.artifacts.some((artifact) => artifact.artifactType === item.artifactType) ? "active" : "ok";
  if (item.provider === "openai") return input.openAIStatus?.status === "connected" || input.openAIStatus?.status === "enabled" ? "active" : "missing";
  if (item.provider === "ollama") return input.ollamaHealth?.available ? "active" : "missing";
  if (item.provider === "gmail") return input.mailProviderStatus?.status === "connected" ? "active" : "missing";
  return "ok";
}

function stationSubtitle(station: RoomStation, input: {
  pendingApprovals: ApprovalGate[];
  connectedTools: ToolDefinition[];
  blockedTools: ToolDefinition[];
  mailProviderStatus?: { status: string };
  databaseStatus?: { databaseConnected: boolean; schemaVersion: number };
  workflowRuns: EndToEndWorkflowRun[];
  alfonzoStatus?: { fallbackActive: boolean; selectedProvider?: string; selectedModel?: string };
}) {
  if (station.id === "approval") return `${input.pendingApprovals.length} pending`;
  if (station.id === "tools") return `${input.connectedTools.length} available / ${input.blockedTools.length} blocked`;
  if (station.id === "mail") return `Gmail ${input.mailProviderStatus?.status?.replace(/_/g, " ") ?? "unknown"}`;
  if (station.id === "system") return input.databaseStatus?.databaseConnected ? `schema ${input.databaseStatus.schemaVersion}` : "database unknown";
  if (station.id === "alfonzo") {
    if (input.alfonzoStatus?.fallbackActive) return "fallback active";
    if (input.alfonzoStatus?.selectedProvider) return `${input.alfonzoStatus.selectedProvider} live`;
    return input.workflowRuns.some((run) => run.status === "running") ? "running" : "idle";
  }
  if (station.id === "learning") return "insights + feedback";
  return station.subtitle;
}

function buildTerminalRows(input: {
  events: AgentWorkspaceEvent[];
  toolExecutions: ToolExecutionRecord[];
  approvals: ApprovalGate[];
  workflowRuns: EndToEndWorkflowRun[];
  routeDecisions: ModelRouteDecision[];
}): TerminalRow[] {
  return [
    ...input.events.slice(0, 40).map<TerminalRow>((event) => ({
      id: `event-${event.id}`,
      time: shortTime(event.createdAt),
      source: event.agentName,
      message: `${event.eventType.replace(/_/g, " ")}: ${event.title}`,
      severity: event.eventType === "failed" || event.eventType === "blocked" ? "danger" : event.eventType === "approval_requested" ? "warning" : event.eventType === "completed" ? "success" : "info",
      kind: event.eventType === "failed" || event.eventType === "blocked" ? "problems" : "events",
    })),
    ...input.toolExecutions.slice(0, 20).map<TerminalRow>((execution) => ({
      id: `tool-${execution.id}`,
      time: shortTime(execution.completedAt || execution.startedAt),
      source: execution.toolName,
      message: `${execution.status.replace(/_/g, " ")}: ${execution.outputPreview || execution.error || execution.actionType}`,
      severity: execution.status === "completed" ? "success" : execution.status === "approval_required" ? "warning" : "danger",
      kind: execution.status === "completed" ? "terminal" : "problems",
    })),
    ...input.approvals.slice(0, 25).map<TerminalRow>((approval) => ({
      id: `approval-${approval.id}`,
      time: shortTime(approval.decidedAt || approval.createdAt),
      source: approval.requestingAgent || "Approval Gate",
      message: `${approval.status}: ${approval.requestedAction}`,
      severity: approval.status === "pending" ? "warning" : approval.status === "approved" ? "success" : "danger",
      kind: "approvals",
    })),
    ...input.workflowRuns.slice(0, 20).map<TerminalRow>((run) => ({
      id: `workflow-${run.id}`,
      time: shortTime(run.completedAt || run.startedAt),
      source: run.name,
      message: `${run.status.replace(/_/g, " ")}: ${run.summary || run.learningSummary || "No summary yet."}`,
      severity: run.status === "failed" ? "danger" : run.status === "paused_for_approval" ? "warning" : run.status === "completed" ? "success" : "info",
      kind: run.status === "failed" ? "problems" : "terminal",
    })),
    ...input.routeDecisions.slice(0, 20).map<TerminalRow>((route) => ({
      id: `route-${route.id}`,
      time: shortTime(route.createdAt),
      source: route.agentName,
      message: `${route.selectedProvider}/${route.selectedModel}: ${route.reason}`,
      severity: route.fallbackUsed ? "warning" : "info",
      kind: "terminal",
    })),
  ].sort((a, b) => b.time.localeCompare(a.time));
}

function shortTime(value?: string) {
  if (!value) return "--:--";
  return value.slice(11, 16) || value;
}
