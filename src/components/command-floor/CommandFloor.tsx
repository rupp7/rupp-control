import {
  Activity,
  Boxes,
  ChevronRight,
  Database,
  DoorOpen,
  Gauge,
  LockKeyhole,
  Mail,
  RefreshCw,
  ShieldAlert,
  Sparkles,
  Wrench,
  X,
} from "lucide-react";
import { useMemo, useState } from "react";
import type { CSSProperties, ReactNode } from "react";
import type {
  AgentArtifact,
  AgentWorkspace,
  AgentWorkspaceEvent,
  AlfonzoStatus,
  ApprovalGate,
  AutonomousRunState,
  CostSummary,
  DatabaseStatus,
  EndToEndWorkflowRun,
  ExecutionSettings,
  ExecutionStatus,
  MailProviderStatus,
  ModelRouteDecision,
  OllamaHealth,
  OpenAIProviderStatus,
  SourceReadinessItem,
  ToolAccessDecision,
  ToolDefinition,
  ToolExecutionRecord,
} from "../../types/mission";
import type { ServiceHealth } from "../../services";
import { formatDateTime } from "../../utils/time";
import { AgentCommunicationsCenter } from "../communications/AgentCommunicationsCenter";

type TerminalTab = "terminal" | "events" | "problems" | "approvals";

export interface CommandFloorProps {
  workspaces: AgentWorkspace[];
  events: AgentWorkspaceEvent[];
  artifacts: AgentArtifact[];
  workflowRuns: EndToEndWorkflowRun[];
  approvalGates: ApprovalGate[];
  tools: ToolDefinition[];
  toolExecutions: ToolExecutionRecord[];
  toolAccessDecisions: ToolAccessDecision[];
  routeDecisions: ModelRouteDecision[];
  alfonzoStatus?: AlfonzoStatus;
  executionSettings?: ExecutionSettings;
  executionStatus?: ExecutionStatus;
  autonomousRunState?: AutonomousRunState;
  databaseStatus?: DatabaseStatus;
  openAIStatus?: OpenAIProviderStatus;
  ollamaHealth?: OllamaHealth;
  mailProviderStatus?: MailProviderStatus;
  costSummary?: CostSummary;
  sourceReadiness: SourceReadinessItem[];
  backendHealth: ServiceHealth;
  onRefresh: () => void;
  onApproveGate: (gateId: string) => void;
  onRejectGate: (gateId: string) => void;
  onSendCommand?: (command: string) => void | Promise<void>;
  onOpenSection: (section: "command" | "operations" | "agents" | "divisions" | "tools" | "live" | "learning" | "system") => void;
}

const zones = [
  { id: "command", name: "Alfonzo Command", division: "Command", icon: Sparkles },
  { id: "local", name: "Local Business Lab", division: "Local Business", icon: Boxes },
  { id: "mail", name: "Mail/Admin Desk", division: "Mail / Admin", icon: Mail },
  { id: "commerce", name: "E-Commerce Studio", division: "E-Commerce", icon: Gauge },
  { id: "tools", name: "Tool Vault", division: "Tools", icon: LockKeyhole },
  { id: "learning", name: "Learning Core", division: "Memory / Learning", icon: Activity },
  { id: "builder", name: "Builder/Code Bay", division: "Builder / Coding", icon: Wrench },
  { id: "approval", name: "Approval Gate", division: "Approvals", icon: ShieldAlert },
  { id: "system", name: "System/Data Core", division: "System", icon: Database },
] as const;

export function CommandFloor({
  workspaces,
  events,
  artifacts,
  workflowRuns,
  approvalGates,
  tools,
  toolExecutions,
  toolAccessDecisions,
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
}: CommandFloorProps) {
  const [selectedAgent, setSelectedAgent] = useState<AgentWorkspace | null>(null);
  const [terminalTab, setTerminalTab] = useState<TerminalTab>("terminal");
  const pendingApprovals = approvalGates.filter((gate) => gate.status === "pending");
  const activeWorkspaces = workspaces.filter((workspace) => ["queued", "working", "waiting_on_agent", "waiting_on_tool", "needs_approval", "blocked"].includes(workspace.status));
  const blockedTools = tools.filter((tool) => ["disabled", "not_configured", "disconnected", "error"].includes(tool.status));
  const connectedTools = tools.filter((tool) => ["available", "connected"].includes(tool.status));
  const recentEvents = events.slice(0, 50);
  const routeByAgent = useMemo(() => latestBy(routeDecisions, (decision) => decision.agentName, (decision) => decision.createdAt), [routeDecisions]);
  const eventsByAgent = useMemo(() => groupBy(events, (event) => event.agentName), [events]);
  const artifactsByAgent = useMemo(() => groupBy(artifacts, (artifact) => artifact.agentName), [artifacts]);
  const latestAlfonzoEvent = events.find((event) => event.agentName.toLowerCase().includes("alfonzo"));
  const importantCommsCount = pendingApprovals.length + events.filter((event) => ["blocked", "failed", "approval_requested"].includes(event.eventType)).length;

  const floorZones = zones.map((zone) => {
    const zoneAgents = agentsForZone(zone.division, workspaces);
    const activeAgents = zoneAgents.filter((agent) => agent.status !== "idle");
    const zoneArtifacts = artifacts.filter((artifact) => artifact.division === zone.division || (zone.id === "approval" && artifact.status === "reviewed"));
    const zoneApprovals = approvalGates.filter((gate) => gate.status === "pending" && (gate.division === zone.division || zone.id === "approval"));
    const zoneTools = tools.filter((tool) => tool.allowedDivisions.includes(zone.division) || (zone.id === "tools" && true));
    const latestEvent = events.find((event) => event.division === zone.division);
    return {
      ...zone,
      agents: zoneAgents,
      activeAgents,
      artifactCount: zoneArtifacts.length,
      approvalCount: zoneApprovals.length,
      blockedToolCount: zoneTools.filter((tool) => ["disabled", "not_configured", "disconnected", "error"].includes(tool.status)).length,
      workflowCount: workflowRuns.filter((run) => run.division === zone.division || (zone.id === "approval" && run.status === "paused_for_approval")).length,
      latestEvent,
      status: zoneApprovals.length ? "needs approval" : activeAgents.some((agent) => ["working", "queued"].includes(agent.status)) ? "active" : zone.id === "tools" && blockedTools.length ? "blocked tools" : "steady",
    };
  });

  const workflowsByStatus = groupWorkflowRuns(workflowRuns);
  const terminalItems = buildTerminalItems({
    tab: terminalTab,
    events: recentEvents,
    decisions: toolAccessDecisions,
    executions: toolExecutions,
    routes: routeDecisions,
    approvals: approvalGates,
    workflows: workflowRuns,
  });

  return (
    <section className="command-floor-shell">
      <div className="command-floor-stage">
        <div className="floor-hero">
          <div>
            <span className="eyebrow">Command Floor</span>
            <h2>Spatial Agent Operations</h2>
            <p>
              Alfonzo coordinates safe local work, agent artifacts, workflow runs, tool access, and approval gates from this floor.
            </p>
            <div className="floor-comms-pulse">
              <span>Latest Alfonzo signal</span>
              <strong>{latestAlfonzoEvent ? latestAlfonzoEvent.title : "No Alfonzo workspace event yet."}</strong>
              <small>{importantCommsCount} important comms</small>
            </div>
          </div>
          <div className="floor-hero-actions">
            <button className="secondary-button" onClick={onRefresh} type="button"><RefreshCw size={15} /> Refresh floor</button>
            <button className="primary-button" onClick={() => onOpenSection("command")} type="button">Open Command Center</button>
          </div>
        </div>

        <div className="spatial-map" aria-label="Mission Control spatial command floor">
          <div className="floor-lane lane-a" />
          <div className="floor-lane lane-b" />
          {floorZones.map((zone, index) => {
            const Icon = zone.icon;
            return (
              <article className={`floor-zone floor-zone-${zone.id}`} key={zone.id} style={{ "--zone-index": index } as CSSProperties}>
                <div className="zone-header">
                  <div className="zone-icon"><Icon size={17} /></div>
                  <div>
                    <h3>{zone.name}</h3>
                    <span>{zone.status}</span>
                  </div>
                </div>
                <div className="station-object" aria-hidden="true">
                  <span className="station-screen" />
                  <span className="station-base" />
                </div>
                <div className="zone-metrics">
                  <span><strong>{zone.activeAgents.length}</strong> active</span>
                  <span><strong>{zone.workflowCount}</strong> workflows</span>
                  <span><strong>{zone.artifactCount}</strong> artifacts</span>
                  <span><strong>{zone.approvalCount}</strong> approvals</span>
                  <span><strong>{zone.blockedToolCount}</strong> blocked tools</span>
                </div>
                <div className="zone-agent-stack">
                  {zone.agents.slice(0, 4).map((agent) => (
                    <button
                      className={`agent-worker state-${agent.status.replace(/_/g, "-")}`}
                      key={agent.id}
                      onClick={() => setSelectedAgent(agent)}
                      title={agentTooltip(agent, routeByAgent[agent.agentName])}
                      type="button"
                    >
                      <span className={`agent-avatar ${divisionClass(agent.division)}`} aria-hidden="true">
                        <span className="agent-face" />
                        <span className="agent-initials">{initials(agent.agentName)}</span>
                      </span>
                      <span>
                        <strong>{shortAgentName(agent.agentName)}</strong>
                        <small>{agent.currentTaskSummary || agent.status.replace(/_/g, " ")}</small>
                      </span>
                    </button>
                  ))}
                  {!zone.agents.length ? <span className="empty-zone">No assigned workspace yet.</span> : null}
                </div>
                <p className="zone-event">{zone.latestEvent ? `${zone.latestEvent.eventType}: ${zone.latestEvent.title}` : "No recent event."}</p>
              </article>
            );
          })}
        </div>

        <div className="workflow-wall">
          <div className="section-heading compact-heading">
            <div>
              <span className="eyebrow">Workflow Board</span>
              <h3>Pipeline wall</h3>
            </div>
            <button className="secondary-button" onClick={() => onOpenSection("operations")} type="button"><ChevronRight size={14} /> Operations</button>
          </div>
          <div className="workflow-columns">
            {(["planned", "running", "paused_for_approval", "completed", "failed"] as const).map((status) => (
              <div className="workflow-column" key={status}>
                <h4>{status.replace(/_/g, " ")}</h4>
                {(workflowsByStatus[status] ?? []).slice(0, 4).map((run) => (
                  <article className="workflow-card" key={run.id}>
                    <strong>{run.name}</strong>
                    <p>{run.summary || run.learningSummary || "Workflow has no summary yet."}</p>
                    <div className="progress-track"><span style={{ width: `${workflowProgress(run)}%` }} /></div>
                    <div className="tag-cloud">
                      <span>{run.division}</span>
                      <span>{run.artifactsCreated.length} artifacts</span>
                      <span>{run.approvalsCreated.length} approvals</span>
                    </div>
                  </article>
                ))}
                {!workflowsByStatus[status]?.length ? <p className="meta-line">No runs.</p> : null}
              </div>
            ))}
          </div>
        </div>

        <TerminalPanel
          activeTab={terminalTab}
          items={terminalItems}
          onChangeTab={setTerminalTab}
          onRefresh={onRefresh}
        />
      </div>

      <aside className="command-floor-rail">
        <SystemOverview
          totalAgents={workspaces.length}
          activeAgents={activeWorkspaces.length}
          activeWorkflows={workflowRuns.filter((run) => ["planned", "running", "paused_for_approval"].includes(run.status)).length}
          pendingApprovals={pendingApprovals.length}
          backendHealth={backendHealth}
          databaseStatus={databaseStatus}
          openAIStatus={openAIStatus}
          ollamaHealth={ollamaHealth}
          mailProviderStatus={mailProviderStatus}
          connectedTools={connectedTools.length}
          blockedTools={blockedTools.length}
          costSummary={costSummary}
          sourceReadiness={sourceReadiness}
          alfonzoStatus={alfonzoStatus}
          executionSettings={executionSettings}
          executionStatus={executionStatus}
          autonomousRunState={autonomousRunState}
        />
        <ApprovalGateWidget
          approvals={pendingApprovals}
          onApprove={onApproveGate}
          onReject={onRejectGate}
          onOpenApprovals={() => onOpenSection("live")}
        />
        <AgentCommunicationsCenter
          compact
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
      </aside>

      {selectedAgent ? (
        <AgentDrawer
          workspace={selectedAgent}
          route={routeByAgent[selectedAgent.agentName]}
          events={eventsByAgent[selectedAgent.agentName] ?? []}
          artifacts={artifactsByAgent[selectedAgent.agentName] ?? []}
          tools={tools.filter((tool) => tool.allowedAgents.includes(selectedAgent.agentName) || tool.allowedAgents.includes("*"))}
          approvals={approvalGates.filter((gate) => gate.requestingAgent === selectedAgent.agentName)}
          onClose={() => setSelectedAgent(null)}
        />
      ) : null}
    </section>
  );
}

function SystemOverview({
  totalAgents,
  activeAgents,
  activeWorkflows,
  pendingApprovals,
  backendHealth,
  databaseStatus,
  openAIStatus,
  ollamaHealth,
  mailProviderStatus,
  connectedTools,
  blockedTools,
  costSummary,
  sourceReadiness,
  alfonzoStatus,
  executionSettings,
  executionStatus,
  autonomousRunState,
}: {
  totalAgents: number;
  activeAgents: number;
  activeWorkflows: number;
  pendingApprovals: number;
  backendHealth: ServiceHealth;
  databaseStatus?: DatabaseStatus;
  openAIStatus?: OpenAIProviderStatus;
  ollamaHealth?: OllamaHealth;
  mailProviderStatus?: MailProviderStatus;
  connectedTools: number;
  blockedTools: number;
  costSummary?: CostSummary;
  sourceReadiness: SourceReadinessItem[];
  alfonzoStatus?: AlfonzoStatus;
  executionSettings?: ExecutionSettings;
  executionStatus?: ExecutionStatus;
  autonomousRunState?: AutonomousRunState;
}) {
  const realReady = sourceReadiness.filter((source) => source.connectedTools.length > 0 || source.realRecordsCount > 0).length;
  return (
    <div className="floor-rail-card minimap-card">
      <div className="card-title-row"><h3>System Overview</h3><Gauge size={15} /></div>
      <div className="minimap-grid">
        <span>Agents<strong>{activeAgents}/{totalAgents}</strong></span>
        <span>Workflows<strong>{activeWorkflows}</strong></span>
        <span>Approvals<strong>{pendingApprovals}</strong></span>
        <span>Tools<strong>{connectedTools}/{connectedTools + blockedTools}</strong></span>
      </div>
      <div className="readiness-stack">
        <StatusLine label="Backend" value={backendHealth.status} />
        <StatusLine label="Database" value={databaseStatus?.databaseConnected ? `schema ${databaseStatus.schemaVersion}` : "unknown"} />
        <StatusLine label="OpenAI" value={openAIStatus?.status ?? "unknown"} />
        <StatusLine label="Ollama" value={ollamaHealth?.available ? "connected" : "disconnected"} />
        <StatusLine label="Gmail" value={mailProviderStatus?.status ?? "unknown"} />
        <StatusLine label="Alfonzo" value={alfonzoStatus?.fallbackActive ? "fallback" : alfonzoStatus?.selectedProvider ?? "unknown"} />
        <StatusLine label="Mode" value={executionSettings?.mode ?? executionStatus?.currentMode ?? "unknown"} />
        <StatusLine label="Run" value={autonomousRunState?.status ?? "idle"} />
      </div>
      <div className="rail-meter">
        <span>Real source readiness</span>
        <div className="progress-track"><span style={{ width: `${sourceReadiness.length ? (realReady / sourceReadiness.length) * 100 : 0}%` }} /></div>
        <small>{realReady} of {sourceReadiness.length || 0} divisions have a connected real source.</small>
      </div>
      <div className="rail-meter">
        <span>Cost today</span>
        <strong>${(costSummary?.dailyEstimatedUsd ?? 0).toFixed(4)}</strong>
        <small>Budget remaining: ${(costSummary?.dailyRemainingUsd ?? 0).toFixed(2)}</small>
      </div>
    </div>
  );
}

function ApprovalGateWidget({ approvals, onApprove, onReject, onOpenApprovals }: { approvals: ApprovalGate[]; onApprove: (gateId: string) => void; onReject: (gateId: string) => void; onOpenApprovals: () => void }) {
  return (
    <div className="floor-rail-card approval-gate-widget">
      <div className="card-title-row">
        <h3>Approval Gate</h3>
        <button className="icon-button" onClick={onOpenApprovals} type="button" aria-label="Open Approval Console"><DoorOpen size={15} /></button>
      </div>
      {approvals.slice(0, 4).map((gate) => (
        <article className={`approval-floor-card risk-${gate.riskLevel}`} key={gate.id}>
          <div className="card-title-row">
            <strong>{gate.approvalType.replace(/_/g, " ")}</strong>
            <span>{gate.riskLevel}</span>
          </div>
          <p>{gate.summary || gate.reason}</p>
          <small>{gate.requestingAgent} / {gate.division}</small>
          <div className="payload-preview">{gate.payloadPreview || gate.requestedAction}</div>
          <div className="button-row">
            <button onClick={() => onApprove(gate.id)} type="button">Approve</button>
            <button className="danger-button" onClick={() => onReject(gate.id)} type="button">Reject</button>
          </div>
        </article>
      ))}
      {!approvals.length ? <p className="meta-line">No pending approval gates.</p> : null}
    </div>
  );
}

function TerminalPanel({ activeTab, items, onChangeTab, onRefresh }: { activeTab: TerminalTab; items: TerminalItem[]; onChangeTab: (tab: TerminalTab) => void; onRefresh: () => void }) {
  const tabs: TerminalTab[] = ["terminal", "events", "problems", "approvals"];
  return (
    <div className="floor-terminal">
      <div className="terminal-header">
        <div className="terminal-tabs">
          {tabs.map((tab) => (
            <button className={activeTab === tab ? "active" : ""} key={tab} onClick={() => onChangeTab(tab)} type="button">{tab}</button>
          ))}
        </div>
        <button className="secondary-button" onClick={onRefresh} type="button"><RefreshCw size={14} />Refresh</button>
      </div>
      <div className="terminal-stream">
        {items.slice(0, 50).map((item) => (
          <div className={`terminal-row tone-${item.tone}`} key={item.id}>
            <span>{item.time}</span>
            <strong>{item.source}</strong>
            <p>{item.message}</p>
          </div>
        ))}
        {!items.length ? <div className="terminal-row"><span>--</span><strong>system</strong><p>No recent records for this tab.</p></div> : null}
      </div>
    </div>
  );
}

function AgentDrawer({ workspace, route, events, artifacts, tools, approvals, onClose }: { workspace: AgentWorkspace; route?: ModelRouteDecision; events: AgentWorkspaceEvent[]; artifacts: AgentArtifact[]; tools: ToolDefinition[]; approvals: ApprovalGate[]; onClose: () => void }) {
  const blockedTools = tools.filter((tool) => ["disabled", "not_configured", "disconnected", "error"].includes(tool.status));
  const availableTools = tools.filter((tool) => ["available", "connected"].includes(tool.status));
  return (
    <div className="agent-drawer-backdrop" role="presentation">
      <aside className="agent-detail-drawer" role="dialog" aria-label={`${workspace.agentName} detail`}>
        <div className="drawer-header">
          <div>
            <span className="eyebrow">{workspace.division}</span>
            <h2>{workspace.agentName}</h2>
          </div>
          <button className="icon-button" onClick={onClose} type="button" aria-label="Close agent details"><X size={16} /></button>
        </div>
        <div className="drawer-status-card">
          <span className={`status-light state-${workspace.status.replace(/_/g, "-")}`} />
          <div>
            <strong>{workspace.status.replace(/_/g, " ")}</strong>
            <p>{workspace.currentTaskSummary || workspace.role || "No active task."}</p>
          </div>
        </div>
        <div className="status-strip compact-status">
          <div><strong>{workspace.level}</strong><span>level</span></div>
          <div><strong>{workspace.xp}</strong><span>XP</span></div>
          <div><strong>{workspace.totalTasksCompleted}</strong><span>done</span></div>
          <div><strong>{workspace.totalTasksFailed}</strong><span>failed</span></div>
        </div>
        <div className="detail-grid">
          <span>Provider/model</span><strong>{route ? `${route.selectedProvider}/${route.selectedModel}` : "no recent route"}</strong>
          <span>Route reason</span><strong>{route?.reason ?? "No route decision yet."}</strong>
          <span>Available tools</span><strong>{availableTools.length}</strong>
          <span>Blocked tools</span><strong>{blockedTools.length}</strong>
          <span>Approval requests</span><strong>{approvals.length}</strong>
          <span>Last activity</span><strong>{workspace.lastActivityAt ? formatDateTime(workspace.lastActivityAt) : "unknown"}</strong>
        </div>
        <DrawerSection title="Recent events">
          {events.slice(0, 6).map((event) => <span key={event.id}>{event.eventType}: {event.title}</span>)}
          {!events.length ? <span>No events yet.</span> : null}
        </DrawerSection>
        <DrawerSection title="Artifacts">
          {artifacts.slice(0, 6).map((artifact) => <span key={artifact.id}>{artifact.artifactType.replace(/_/g, " ")} / {artifact.status}: {artifact.title}</span>)}
          {!artifacts.length ? <span>No artifacts yet.</span> : null}
        </DrawerSection>
        <DrawerSection title="Blocked tools">
          {blockedTools.slice(0, 8).map((tool) => <span key={tool.id}>{tool.name}: {tool.status.replace(/_/g, " ")}</span>)}
          {!blockedTools.length ? <span>No blocked tools for this workspace.</span> : null}
        </DrawerSection>
      </aside>
    </div>
  );
}

function DrawerSection({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="drawer-section">
      <strong>{title}</strong>
      <div>{children}</div>
    </div>
  );
}

function StatusLine({ label, value }: { label: string; value: string }) {
  return (
    <div className="status-line">
      <span>{label}</span>
      <strong>{value.replace(/_/g, " ")}</strong>
    </div>
  );
}

type TerminalItem = {
  id: string;
  time: string;
  source: string;
  message: string;
  tone: "info" | "success" | "warning" | "danger";
};

function buildTerminalItems(input: {
  tab: TerminalTab;
  events: AgentWorkspaceEvent[];
  decisions: ToolAccessDecision[];
  executions: ToolExecutionRecord[];
  routes: ModelRouteDecision[];
  approvals: ApprovalGate[];
  workflows: EndToEndWorkflowRun[];
}): TerminalItem[] {
  if (input.tab === "events") {
    return input.events.map<TerminalItem>((event) => ({ id: event.id, time: shortTime(event.createdAt), source: event.agentName, message: `${event.eventType}: ${event.title}`, tone: toneForEvent(event.eventType) }));
  }
  if (input.tab === "problems") {
    return [
      ...input.decisions.filter((decision) => decision.decision !== "allowed").map<TerminalItem>((decision) => ({ id: decision.id, time: shortTime(decision.createdAt), source: decision.toolName, message: decision.reason, tone: decision.decision === "approval_required" ? "warning" : "danger" })),
      ...input.executions.filter((execution) => execution.status !== "completed").map<TerminalItem>((execution) => ({ id: execution.id, time: shortTime(execution.startedAt), source: execution.toolName, message: execution.error || execution.outputPreview || execution.status, tone: execution.status === "approval_required" ? "warning" : "danger" })),
    ];
  }
  if (input.tab === "approvals") {
    return input.approvals.map<TerminalItem>((gate) => ({ id: gate.id, time: shortTime(gate.createdAt), source: gate.requestingAgent || "Approval Gate", message: `${gate.status}: ${gate.requestedAction}`, tone: gate.status === "pending" ? "warning" : gate.status === "approved" ? "success" : "danger" }));
  }
  return [
    ...input.events.slice(0, 18).map<TerminalItem>((event) => ({ id: `event-${event.id}`, time: shortTime(event.createdAt), source: event.agentName, message: `${event.eventType}: ${event.title}`, tone: toneForEvent(event.eventType) })),
    ...input.routes.slice(0, 10).map<TerminalItem>((route) => ({ id: `route-${route.id}`, time: shortTime(route.createdAt), source: route.agentName, message: `${route.selectedProvider}/${route.selectedModel}: ${route.reason}`, tone: route.fallbackUsed ? "warning" : "info" })),
    ...input.workflows.slice(0, 8).map<TerminalItem>((run) => ({ id: `workflow-${run.id}`, time: shortTime(run.startedAt), source: run.name, message: `${run.status.replace(/_/g, " ")}: ${run.summary}`, tone: run.status === "failed" ? "danger" : run.status === "paused_for_approval" ? "warning" : "success" })),
  ].sort((a, b) => b.time.localeCompare(a.time));
}

function agentsForZone(division: string, workspaces: AgentWorkspace[]) {
  if (division === "Approvals") return workspaces.filter((workspace) => workspace.status === "needs_approval");
  if (division === "Tools") return workspaces.filter((workspace) => ["Tool Access Agent", "Runtime/Model Router Agent"].includes(workspace.agentName));
  if (division === "System") return workspaces.filter((workspace) => ["Alfonzo - Boss Agent", "Memory Learning Agent"].includes(workspace.agentName));
  return workspaces.filter((workspace) => workspace.division === division);
}

function groupWorkflowRuns(runs: EndToEndWorkflowRun[]) {
  return runs.reduce<Record<string, EndToEndWorkflowRun[]>>((groups, run) => {
    groups[run.status] = groups[run.status] ? [...groups[run.status], run] : [run];
    return groups;
  }, {});
}

function workflowProgress(run: EndToEndWorkflowRun) {
  if (run.status === "completed") return 100;
  if (run.status === "failed") return 20;
  if (run.status === "paused_for_approval") return 72;
  if (run.status === "running") return 45;
  return 12;
}

function shortAgentName(name: string) {
  return name.replace("Alfonzo - ", "").replace(" Agent", "");
}

function initials(name: string) {
  return shortAgentName(name)
    .split(/\s|\/|-/)
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join("") || "A";
}

function divisionClass(division: string) {
  const normalized = division.toLowerCase();
  if (normalized.includes("local")) return "agent-avatar-local";
  if (normalized.includes("mail")) return "agent-avatar-mail";
  if (normalized.includes("commerce")) return "agent-avatar-commerce";
  if (normalized.includes("memory") || normalized.includes("learning")) return "agent-avatar-learning";
  if (normalized.includes("builder") || normalized.includes("coding")) return "agent-avatar-builder";
  if (normalized.includes("command")) return "agent-avatar-command";
  return "agent-avatar-system";
}

function agentTooltip(agent: AgentWorkspace, route?: ModelRouteDecision) {
  return [
    agent.agentName,
    agent.role,
    `Status: ${agent.status.replace(/_/g, " ")}`,
    `Task: ${agent.currentTaskSummary || "No active task"}`,
    route ? `Model: ${route.selectedProvider}/${route.selectedModel}` : "Model: no recent route",
    `Last activity: ${agent.lastActivityAt ? formatDateTime(agent.lastActivityAt) : "unknown"}`,
  ].join("\n");
}

function shortTime(value?: string) {
  if (!value) return "--";
  return value.slice(11, 19) || value;
}

function toneForEvent(eventType: string): TerminalItem["tone"] {
  if (["failed", "blocked"].includes(eventType)) return "danger";
  if (["approval_requested"].includes(eventType)) return "warning";
  if (["completed", "learned", "reviewed", "tested"].includes(eventType)) return "success";
  return "info";
}

function groupBy<T>(items: T[], keyFn: (item: T) => string): Record<string, T[]> {
  return items.reduce<Record<string, T[]>>((groups, item) => {
    const key = keyFn(item);
    groups[key] = groups[key] ? [...groups[key], item] : [item];
    return groups;
  }, {});
}

function latestBy<T>(items: T[], keyFn: (item: T) => string, dateFn: (item: T) => string | undefined): Record<string, T> {
  return items.reduce<Record<string, T>>((latest, item) => {
    const key = keyFn(item);
    const current = latest[key];
    if (!current || String(dateFn(item) ?? "") > String(dateFn(current) ?? "")) {
      latest[key] = item;
    }
    return latest;
  }, {});
}
