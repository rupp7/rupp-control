import { CheckCircle2, MessageSquare, Send, XCircle } from "lucide-react";
import { useMemo, useState } from "react";
import type {
  AgentArtifact,
  AgentWorkspace,
  AgentWorkspaceEvent,
  ApprovalGate,
  EndToEndWorkflowRun,
  ToolExecutionRecord,
} from "../../types/mission";

type MessageType =
  | "status_update"
  | "task_assignment"
  | "handoff"
  | "question"
  | "approval_request"
  | "artifact_ready"
  | "warning"
  | "error"
  | "user_message"
  | "alfonzo_decision";

type AgentMessage = {
  id: string;
  senderAgent: string;
  senderRole?: string;
  senderDivision?: string;
  recipientAgent?: string;
  channel: string;
  messageType: MessageType;
  content: string;
  relatedArtifactId?: string;
  relatedApprovalGateId?: string;
  createdAt: string;
  readAt?: string;
};

interface AgentCommunicationsCenterProps {
  workspaces: AgentWorkspace[];
  events: AgentWorkspaceEvent[];
  artifacts: AgentArtifact[];
  workflowRuns: EndToEndWorkflowRun[];
  approvalGates: ApprovalGate[];
  toolExecutions: ToolExecutionRecord[];
  selectedAgentName?: string;
  compact?: boolean;
  onApproveGate: (gateId: string) => void;
  onRejectGate: (gateId: string) => void;
  onSendToAlfonzo?: (message: string) => void | Promise<void>;
  onSelectAgent?: (agent: AgentWorkspace) => void;
  onOpenApprovals?: () => void;
}

const baseChannels = [
  { id: "command", label: "#command" },
  { id: "approvals", label: "#approvals" },
  { id: "local-business", label: "#local-business" },
  { id: "mail-admin", label: "#mail-admin" },
  { id: "ecommerce", label: "#ecommerce" },
  { id: "system", label: "#system" },
];

export function AgentCommunicationsCenter({
  workspaces,
  events,
  artifacts,
  workflowRuns,
  approvalGates,
  toolExecutions,
  selectedAgentName,
  compact = false,
  onApproveGate,
  onRejectGate,
  onSendToAlfonzo,
  onSelectAgent,
  onOpenApprovals,
}: AgentCommunicationsCenterProps) {
  const [activeChannel, setActiveChannel] = useState("command");
  const [activeFilter, setActiveFilter] = useState<"all" | "alfonzo" | "approvals" | "errors" | "selected">("all");
  const [recipient, setRecipient] = useState("Alfonzo - Boss Agent");
  const [instructionMode, setInstructionMode] = useState(true);
  const [draft, setDraft] = useState("");
  const [localMessages, setLocalMessages] = useState<AgentMessage[]>([]);

  const workspaceByAgent = useMemo(() => new Map(workspaces.map((workspace) => [workspace.agentName, workspace])), [workspaces]);
  const derivedMessages = useMemo(
    () => deriveMessages({ events, artifacts, workflowRuns, approvalGates, toolExecutions }),
    [events, artifacts, workflowRuns, approvalGates, toolExecutions],
  );
  const channels = useMemo(() => {
    const directChannels = workspaces.slice(0, compact ? 4 : 12).map((workspace) => ({
      id: `agent:${workspace.agentName}`,
      label: `@${shortAgentName(workspace.agentName)}`,
    }));
    return [...baseChannels, ...directChannels];
  }, [compact, workspaces]);

  const messages = [...localMessages, ...derivedMessages]
    .filter((message) => channelMatches(message, activeChannel))
    .filter((message) => filterMatches(message, activeFilter, selectedAgentName))
    .sort((a, b) => b.createdAt.localeCompare(a.createdAt))
    .slice(0, compact ? 12 : 60);

  const pendingApprovalCount = approvalGates.filter((gate) => gate.status === "pending").length;

  function sendMessage() {
    const content = draft.trim();
    if (!content) return;
    const selectedWorkspace = workspaceByAgent.get(recipient);
    const message: AgentMessage = {
      id: `local-${Date.now()}`,
      senderAgent: "User",
      senderRole: "Operator",
      senderDivision: "Command",
      recipientAgent: recipient,
      channel: selectedWorkspace ? `agent:${selectedWorkspace.agentName}` : "command",
      messageType: "user_message",
      content,
      createdAt: new Date().toISOString(),
    };
    setLocalMessages((current) => [message, ...current]);
    setDraft("");
    if (instructionMode && recipient.includes("Alfonzo") && onSendToAlfonzo) {
      void onSendToAlfonzo(content);
    }
  }

  return (
    <section className={`agent-comms-center ${compact ? "compact" : ""}`}>
      <div className="comms-heading">
        <div>
          <span className="eyebrow">Agent Comms</span>
          <h3>Internal operations channel</h3>
        </div>
        <span className={pendingApprovalCount ? "comms-alert active" : "comms-alert"}>{pendingApprovalCount} approvals</span>
      </div>

      <div className="comms-filter-row">
        {(["all", "alfonzo", "approvals", "errors", "selected"] as const).map((filter) => (
          <button
            className={activeFilter === filter ? "active" : ""}
            disabled={filter === "selected" && !selectedAgentName}
            key={filter}
            onClick={() => setActiveFilter(filter)}
            type="button"
          >
            {filter}
          </button>
        ))}
      </div>

      <div className="comms-layout">
        {!compact ? (
          <nav className="comms-channels" aria-label="Agent communication channels">
            {channels.map((channel) => (
              <button className={activeChannel === channel.id ? "active" : ""} key={channel.id} onClick={() => setActiveChannel(channel.id)} type="button">
                {channel.label}
              </button>
            ))}
          </nav>
        ) : null}

        <div className="comms-stream">
          {messages.map((message) => {
            const relatedApproval = message.relatedApprovalGateId ? approvalGates.find((gate) => gate.id === message.relatedApprovalGateId) : undefined;
            const senderWorkspace = workspaceByAgent.get(message.senderAgent);
            return (
              <article className={`comms-message message-${message.messageType}`} key={message.id}>
                <button
                  className="comms-avatar"
                  disabled={!senderWorkspace}
                  onClick={() => senderWorkspace && onSelectAgent?.(senderWorkspace)}
                  title={message.senderAgent}
                  type="button"
                >
                  {initials(message.senderAgent)}
                </button>
                <div className="comms-message-body">
                  <div className="comms-meta">
                    <strong>{message.senderAgent}</strong>
                    <span>{message.senderDivision || senderWorkspace?.division || message.channel}</span>
                    <small>{shortTime(message.createdAt)}</small>
                  </div>
                  <p>{message.content}</p>
                  <div className="tag-cloud">
                    <span>{message.messageType.replace(/_/g, " ")}</span>
                    {message.recipientAgent ? <span>to {shortAgentName(message.recipientAgent)}</span> : null}
                  </div>
                  {relatedApproval ? (
                    <div className={`comms-approval-card risk-${relatedApproval.riskLevel}`}>
                      <div>
                        <strong>{relatedApproval.approvalType.replace(/_/g, " ")}</strong>
                        <span>{relatedApproval.riskLevel || "risk unknown"}</span>
                      </div>
                      <p>{relatedApproval.payloadPreview || relatedApproval.summary || relatedApproval.requestedAction}</p>
                      <div className="button-row">
                        <button onClick={() => onApproveGate(relatedApproval.id)} type="button"><CheckCircle2 size={14} /> Approve</button>
                        <button className="danger-button" onClick={() => onRejectGate(relatedApproval.id)} type="button"><XCircle size={14} /> Reject</button>
                        {onOpenApprovals ? <button className="secondary-button" onClick={onOpenApprovals} type="button">Open console</button> : null}
                      </div>
                    </div>
                  ) : null}
                </div>
              </article>
            );
          })}
          {!messages.length ? (
            <div className="comms-empty">
              <MessageSquare size={18} />
              <span>No messages for this channel/filter yet. Agent communications appear when real workspace events, artifacts, tools, or approvals exist.</span>
            </div>
          ) : null}
        </div>
      </div>

      <div className="comms-compose">
        <select value={recipient} onChange={(event) => setRecipient(event.target.value)}>
          <option value="Alfonzo - Boss Agent">Alfonzo</option>
          {workspaces.map((workspace) => <option key={workspace.id} value={workspace.agentName}>{workspace.agentName}</option>)}
        </select>
        <textarea
          placeholder="Message Alfonzo or an agent. Unsafe actions still require approval."
          value={draft}
          onChange={(event) => setDraft(event.target.value)}
        />
        <div className="comms-compose-actions">
          <label>
            <input checked={instructionMode} onChange={(event) => setInstructionMode(event.target.checked)} type="checkbox" />
            Send Alfonzo instructions
          </label>
          <button className="primary-button" onClick={sendMessage} type="button"><Send size={14} /> Send</button>
        </div>
      </div>
    </section>
  );
}

function deriveMessages(input: {
  events: AgentWorkspaceEvent[];
  artifacts: AgentArtifact[];
  workflowRuns: EndToEndWorkflowRun[];
  approvalGates: ApprovalGate[];
  toolExecutions: ToolExecutionRecord[];
}): AgentMessage[] {
  const eventMessages = input.events.slice(0, 80).map<AgentMessage>((event) => ({
    id: `event-${event.id}`,
    senderAgent: event.agentName,
    senderDivision: event.division,
    channel: channelForDivision(event.division),
    messageType: messageTypeForEvent(event.eventType),
    content: event.description || `${event.eventType.replace(/_/g, " ")}: ${event.title}`,
    relatedApprovalGateId: event.relatedApprovalGateId,
    createdAt: event.createdAt,
  }));

  const artifactMessages = input.artifacts.slice(0, 40).map<AgentMessage>((artifact) => ({
    id: `artifact-${artifact.id}`,
    senderAgent: artifact.agentName,
    senderDivision: artifact.division,
    channel: channelForDivision(artifact.division),
    messageType: "artifact_ready",
    content: `${artifact.artifactType.replace(/_/g, " ")} ready: ${artifact.title}`,
    relatedArtifactId: artifact.id,
    createdAt: artifact.updatedAt || artifact.createdAt,
  }));

  const workflowMessages = input.workflowRuns.slice(0, 30).map<AgentMessage>((run) => ({
    id: `workflow-${run.id}`,
    senderAgent: "Alfonzo - Boss Agent",
    senderDivision: run.division,
    channel: channelForDivision(run.division),
    messageType: run.status === "paused_for_approval" ? "approval_request" : run.status === "failed" ? "error" : "alfonzo_decision",
    content: `${run.name} is ${run.status.replace(/_/g, " ")}. ${run.summary || run.learningSummary || "No summary recorded yet."}`,
    createdAt: run.completedAt || run.startedAt,
  }));

  const approvalMessages = input.approvalGates.slice(0, 40).map<AgentMessage>((gate) => ({
    id: `approval-${gate.id}`,
    senderAgent: gate.requestingAgent || "Approval Gate",
    senderDivision: gate.division || "Approvals",
    channel: "approvals",
    messageType: "approval_request",
    content: `${gate.status === "pending" ? "Approval needed" : `Approval ${gate.status}`}: ${gate.summary || gate.reason || gate.requestedAction}`,
    relatedApprovalGateId: gate.id,
    createdAt: gate.decidedAt || gate.createdAt,
  }));

  const toolMessages = input.toolExecutions.slice(0, 40).map<AgentMessage>((execution) => ({
    id: `tool-${execution.id}`,
    senderAgent: execution.agentName,
    senderDivision: execution.division,
    channel: execution.status === "approval_required" ? "approvals" : "system",
    messageType: execution.status === "completed" ? "status_update" : execution.status === "approval_required" ? "approval_request" : execution.status === "failed" ? "error" : "warning",
    content: `${execution.toolName} ${execution.status.replace(/_/g, " ")}: ${execution.outputPreview || execution.error || execution.actionType}`,
    relatedApprovalGateId: execution.approvalGateId,
    createdAt: execution.completedAt || execution.startedAt,
  }));

  return [...eventMessages, ...artifactMessages, ...workflowMessages, ...approvalMessages, ...toolMessages];
}

function channelForDivision(division?: string) {
  if (!division) return "command";
  const normalized = division.toLowerCase();
  if (normalized.includes("mail")) return "mail-admin";
  if (normalized.includes("commerce")) return "ecommerce";
  if (normalized.includes("local")) return "local-business";
  if (normalized.includes("tool") || normalized.includes("system") || normalized.includes("memory")) return "system";
  if (normalized.includes("approval")) return "approvals";
  return "command";
}

function channelMatches(message: AgentMessage, activeChannel: string) {
  if (activeChannel === "command") return true;
  if (activeChannel.startsWith("agent:")) {
    const agent = activeChannel.slice(6);
    return message.senderAgent === agent || message.recipientAgent === agent;
  }
  return message.channel === activeChannel;
}

function filterMatches(message: AgentMessage, filter: "all" | "alfonzo" | "approvals" | "errors" | "selected", selectedAgentName?: string) {
  if (filter === "all") return true;
  if (filter === "alfonzo") return message.senderAgent.toLowerCase().includes("alfonzo") || message.recipientAgent?.toLowerCase().includes("alfonzo");
  if (filter === "approvals") return message.messageType === "approval_request";
  if (filter === "errors") return ["error", "warning"].includes(message.messageType);
  if (filter === "selected") return Boolean(selectedAgentName && (message.senderAgent === selectedAgentName || message.recipientAgent === selectedAgentName));
  return true;
}

function messageTypeForEvent(eventType: AgentWorkspaceEvent["eventType"]): MessageType {
  if (eventType === "assigned") return "task_assignment";
  if (eventType === "approval_requested") return "approval_request";
  if (eventType === "drafted") return "artifact_ready";
  if (eventType === "blocked") return "warning";
  if (eventType === "failed") return "error";
  if (eventType === "reviewed" || eventType === "tested") return "handoff";
  if (eventType === "learned") return "alfonzo_decision";
  return "status_update";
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

function shortTime(value?: string) {
  if (!value) return "--";
  return value.slice(11, 16) || value;
}
