import { useEffect, useMemo, useState } from "react";
import { Columns3, MessageSquare, RefreshCw, Send, ShieldAlert } from "lucide-react";
import {
  createKanbanCard,
  createSlackChannelMapping,
  fetchAgentWorkspaceEvents,
  fetchAgentWorkspaces,
  fetchApprovalGates,
  fetchKanbanBoards,
  fetchKanbanCards,
  fetchSlackChannels,
  fetchSlackChannelMappings,
  fetchSlackCommands,
  fetchSlackMessages,
  fetchSlackSocketStatus,
  fetchSlackStatus,
  postSlackTestMessage,
  syncSlackAgentEvent,
  syncSlackApproval,
  syncKanbanCardToSlack,
  testSlackProvider,
} from "../../services/backendClient";
import type {
  AgentWorkspaceEvent,
  ApprovalGate,
  KanbanBoard,
  KanbanCard,
  KanbanCardStatus,
  SlackChannel,
  SlackChannelMapping,
  SlackChannelPurpose,
  SlackCommandRecord,
  SlackMessageRecord,
  SlackProviderStatus,
  SlackSocketStatus,
} from "../../types/mission";

const channelPurposes: SlackChannelPurpose[] = [
  "alfonzo_command",
  "agent_activity",
  "approvals",
  "local_business",
  "mail_admin",
  "ecommerce",
  "system_alerts",
  "kanban",
];

const columns: { id: KanbanCardStatus; label: string }[] = [
  { id: "todo", label: "Todo" },
  { id: "in_progress", label: "In Progress" },
  { id: "review", label: "Review" },
  { id: "blocked", label: "Blocked" },
  { id: "done", label: "Done" },
];

export function SlackKanbanPanel() {
  const [status, setStatus] = useState<SlackProviderStatus | null>(null);
  const [socketStatus, setSocketStatus] = useState<SlackSocketStatus | null>(null);
  const [channels, setChannels] = useState<SlackChannel[]>([]);
  const [mappings, setMappings] = useState<SlackChannelMapping[]>([]);
  const [messages, setMessages] = useState<SlackMessageRecord[]>([]);
  const [commands, setCommands] = useState<SlackCommandRecord[]>([]);
  const [approvals, setApprovals] = useState<ApprovalGate[]>([]);
  const [sampleEvent, setSampleEvent] = useState<AgentWorkspaceEvent | null>(null);
  const [boards, setBoards] = useState<KanbanBoard[]>([]);
  const [cards, setCards] = useState<KanbanCard[]>([]);
  const [selectedBoardId, setSelectedBoardId] = useState<string>("");
  const [mappingPurpose, setMappingPurpose] = useState<SlackChannelPurpose>("agent_activity");
  const [mappingChannelId, setMappingChannelId] = useState("");
  const [mappingChannelName, setMappingChannelName] = useState("");
  const [newCardTitle, setNewCardTitle] = useState("");
  const [newCardDescription, setNewCardDescription] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    void refresh();
  }, []);

  useEffect(() => {
    if (!selectedBoardId && boards[0]) {
      setSelectedBoardId(boards[0].id);
    }
  }, [boards, selectedBoardId]);

  useEffect(() => {
    if (selectedBoardId) {
      void refreshCards(selectedBoardId);
    }
  }, [selectedBoardId]);

  const selectedBoard = useMemo(
    () => boards.find((board) => board.id === selectedBoardId),
    [boards, selectedBoardId],
  );
  const pendingApproval = useMemo(
    () => approvals.find((approval) => approval.status === "pending") ?? approvals[0],
    [approvals],
  );
  const channelsAvailable = channels.length > 0;
  const checklist = [
    { label: "Bot token detected", done: Boolean(status?.botTokenDetected) },
    { label: "App token detected", done: Boolean(status?.appTokenDetected) },
    { label: "Signing secret detected", done: Boolean(status?.signingSecretDetected) },
    { label: "Socket Mode enabled", done: Boolean(status?.socketModeEnabled) },
    { label: "Auth test connected", done: status?.status === "connected" },
    { label: "Channels list available", done: channelsAvailable },
    { label: "Required mappings started", done: channelPurposes.some((purpose) => mappings.some((mapping) => mapping.channelPurpose === purpose)) },
    { label: "Approval sync mapping", done: mappings.some((mapping) => mapping.channelPurpose === "approvals" && mapping.enabled) },
    { label: "Agent event sync mapping", done: mappings.some((mapping) => mapping.channelPurpose === "agent_activity" && mapping.enabled) },
    { label: "Kanban sync mapping", done: mappings.some((mapping) => mapping.channelPurpose === "kanban" && mapping.enabled) },
  ];

  async function refresh() {
    setBusy(true);
    setError(null);
    try {
      const [nextStatus, nextSocketStatus, nextMappings, nextMessages, nextCommands, nextBoards, nextApprovals] = await Promise.all([
        fetchSlackStatus(),
        fetchSlackSocketStatus(),
        fetchSlackChannelMappings(),
        fetchSlackMessages(),
        fetchSlackCommands(),
        fetchKanbanBoards(),
        fetchApprovalGates(),
      ]);
      setStatus(nextStatus);
      setSocketStatus(nextSocketStatus);
      setMappings(nextMappings);
      setMessages(nextMessages);
      setCommands(nextCommands);
      setBoards(nextBoards);
      setApprovals(nextApprovals);
      const workspaces = await fetchAgentWorkspaces();
      if (workspaces[0]) {
        const events = await fetchAgentWorkspaceEvents(workspaces[0].agentName);
        setSampleEvent(events[0] ?? null);
      }
      if (nextBoards[0]) {
        await refreshCards(selectedBoardId || nextBoards[0].id);
      }
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to refresh Slack/Kanban data.");
    } finally {
      setBusy(false);
    }
  }

  async function refreshCards(boardId: string) {
    try {
      setCards(await fetchKanbanCards(boardId));
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to refresh Kanban cards.");
    }
  }

  async function addMapping() {
    setBusy(true);
    setError(null);
    try {
      await createSlackChannelMapping({
        channelPurpose: mappingPurpose,
        slackChannelId: mappingChannelId.trim(),
        slackChannelName: mappingChannelName.trim() || mappingChannelId.trim(),
        enabled: true,
        postAgentUpdates: mappingPurpose === "agent_activity",
        postApprovals: mappingPurpose === "approvals",
        postErrors: mappingPurpose === "system_alerts",
        postWorkflowSummaries: mappingPurpose === "agent_activity" || mappingPurpose === "kanban",
        minimumImportance: "important",
        ingestCommands: mappingPurpose === "alfonzo_command",
      });
      setMappingChannelId("");
      setMappingChannelName("");
      await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to create Slack mapping.");
    } finally {
      setBusy(false);
    }
  }

  async function addCard() {
    if (!selectedBoardId || !newCardTitle.trim()) {
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await createKanbanCard(selectedBoardId, {
        title: newCardTitle.trim(),
        description: newCardDescription.trim(),
        status: "todo",
        priority: "medium",
      });
      setNewCardTitle("");
      setNewCardDescription("");
      await refreshCards(selectedBoardId);
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to create Kanban card.");
    } finally {
      setBusy(false);
    }
  }

  async function sendTestMessage() {
    setBusy(true);
    setError(null);
    try {
      await postSlackTestMessage(mappings.find((mapping) => mapping.enabled)?.slackChannelId);
      await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Slack test message was blocked.");
    } finally {
      setBusy(false);
    }
  }

  async function runSlackTest() {
    setBusy(true);
    setError(null);
    try {
      setStatus(await testSlackProvider());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Slack provider test failed.");
    } finally {
      setBusy(false);
    }
  }

  async function loadChannels() {
    setBusy(true);
    setError(null);
    try {
      setChannels(await fetchSlackChannels());
    } catch (caught) {
      setChannels([]);
      setError(caught instanceof Error ? caught.message : "Slack channels are unavailable.");
    } finally {
      setBusy(false);
    }
  }

  async function syncTestApproval() {
    if (!pendingApproval) {
      setError("No approval gate exists to test Slack approval sync.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await syncSlackApproval(pendingApproval.id);
      await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Slack approval sync was blocked.");
    } finally {
      setBusy(false);
    }
  }

  async function syncTestAgentEvent() {
    if (!sampleEvent) {
      setError("No agent workspace event exists to test Slack agent event sync.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      await syncSlackAgentEvent(sampleEvent.id);
      await refresh();
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Slack agent event sync was blocked.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="panel slack-kanban-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">Slack + Kanban</span>
          <h2>Slack Agent Command Center</h2>
        </div>
        <button className="secondary-button" onClick={refresh} type="button" disabled={busy}>
          <RefreshCw size={15} />
          Refresh
        </button>
      </div>

      <p className="section-purpose">
        Mirror agent updates, approval requests, and Kanban cards into mapped Slack channels. Slack posting is disabled until tokens and channel mappings are configured.
      </p>

      {error && <p className="error-text">{error}</p>}

      <div className="command-summary-grid">
        <article className="mini-panel">
          <strong>{status?.status.replace(/_/g, " ") ?? "unknown"}</strong>
          <p>Slack provider</p>
        </article>
        <article className="mini-panel">
          <strong>{status?.workspaceName ?? "not connected"}</strong>
          <p>Workspace</p>
        </article>
        <article className="mini-panel">
          <strong>{socketStatus?.status.replace(/_/g, " ") ?? "unknown"}</strong>
          <p>Socket Mode</p>
        </article>
        <article className="mini-panel">
          <strong>{mappings.filter((mapping) => mapping.enabled).length}</strong>
          <p>Enabled channel mappings</p>
        </article>
      </div>

      <article className="mini-panel runtime-section">
        <div className="card-title-row">
          <h3>Slack Setup Checklist</h3>
          <ShieldAlert size={15} />
        </div>
        <div className="readiness-checklist">
          {checklist.map((item) => (
            <div className="readiness-row" key={item.label}>
              <span className={`status-dot ${item.done ? "status-online" : "status-warning"}`} />
              <span>{item.label}</span>
              <strong>{item.done ? "ready" : "needed"}</strong>
            </div>
          ))}
        </div>
        <div className="action-row wrap">
          <button className="secondary-button" onClick={runSlackTest} disabled={busy} type="button">Test Auth</button>
          <button className="secondary-button" onClick={loadChannels} disabled={busy} type="button">List Channels</button>
          <button className="secondary-button" onClick={sendTestMessage} disabled={busy || mappings.length === 0} type="button">Send Test Message</button>
          <button className="secondary-button" onClick={syncTestApproval} disabled={busy || !pendingApproval} type="button">Sync Test Approval</button>
          <button className="secondary-button" onClick={syncTestAgentEvent} disabled={busy || !sampleEvent} type="button">Sync Test Agent Event</button>
          <a className="secondary-button" href="#slack-setup-docs">Setup Docs</a>
        </div>
        {channels.length > 0 && (
          <div className="tag-cloud">
            {channels.slice(0, 12).map((channel) => (
              <span key={channel.id}>#{channel.name}{channel.isPrivate ? " private" : ""}</span>
            ))}
          </div>
        )}
      </article>

      {status?.status === "not_configured" && (
        <article className="mini-panel guardrail-note">
          <div className="card-title-row">
            <h3>Setup Required</h3>
            <ShieldAlert size={15} />
          </div>
          <p>Set `SLACK_BOT_TOKEN` in the backend environment. Optional Socket Mode also needs `SLACK_APP_TOKEN` and `SLACK_SOCKET_MODE_ENABLED=true`.</p>
          <p>No Slack token is stored in SQLite or shown in the frontend.</p>
        </article>
      )}

      <div className="runtime-grid">
        <section className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Channel Mappings</h3>
            <MessageSquare size={15} />
          </div>
          <div className="form-grid compact-form">
            <label>
              Purpose
              <select value={mappingPurpose} onChange={(event) => setMappingPurpose(event.target.value as SlackChannelPurpose)}>
                {channelPurposes.map((purpose) => (
                  <option key={purpose} value={purpose}>{purpose.replace(/_/g, " ")}</option>
                ))}
              </select>
            </label>
            <label>
              Channel ID
              <input value={mappingChannelId} onChange={(event) => setMappingChannelId(event.target.value)} placeholder="C0123ABCDEF" />
            </label>
            <label>
              Channel Name
              <input value={mappingChannelName} onChange={(event) => setMappingChannelName(event.target.value)} placeholder="mission-control" />
            </label>
            <button className="primary-button" onClick={addMapping} disabled={!mappingChannelId.trim() || busy} type="button">Add Mapping</button>
          </div>
          {mappings.map((mapping) => (
            <article className="compact-record" key={mapping.id}>
              <strong>#{mapping.slackChannelName}</strong>
              <p>{mapping.channelPurpose.replace(/_/g, " ")} / {mapping.enabled ? "enabled" : "disabled"}</p>
              <div className="tag-cloud">
                {mapping.postAgentUpdates && <span>agent updates</span>}
                {mapping.postApprovals && <span>approvals</span>}
                {mapping.postErrors && <span>errors</span>}
                {mapping.postWorkflowSummaries && <span>summaries</span>}
                <span>{mapping.minimumImportance}+ importance</span>
                {mapping.ingestCommands && <span>commands</span>}
              </div>
            </article>
          ))}
          {mappings.length === 0 && <p className="meta-line">No Slack channels mapped yet.</p>}
          <button className="secondary-button" onClick={runSlackTest} disabled={busy} type="button">Test Slack Auth</button>
          <button className="secondary-button" onClick={sendTestMessage} disabled={busy || mappings.length === 0} type="button">
            <Send size={14} />
            Post Test Message
          </button>
        </section>

        <section className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Kanban Board</h3>
            <Columns3 size={15} />
          </div>
          <label className="compact-select">
            Board
            <select value={selectedBoardId} onChange={(event) => setSelectedBoardId(event.target.value)}>
              {boards.map((board) => <option key={board.id} value={board.id}>{board.name}</option>)}
            </select>
          </label>
          <div className="form-grid compact-form">
            <input value={newCardTitle} onChange={(event) => setNewCardTitle(event.target.value)} placeholder="New card title" />
            <input value={newCardDescription} onChange={(event) => setNewCardDescription(event.target.value)} placeholder="Description" />
            <button className="primary-button" onClick={addCard} disabled={!selectedBoard || !newCardTitle.trim() || busy} type="button">Create Card</button>
          </div>
          <div className="kanban-board">
            {columns.map((column) => (
              <div className="kanban-column" key={column.id}>
                <h4>{column.label}</h4>
                {cards.filter((card) => card.status === column.id).map((card) => (
                  <article className="kanban-card" key={card.id}>
                    <strong>{card.title}</strong>
                    <p>{card.description || "No description."}</p>
                    <div className="lead-meta-grid">
                      <span>Priority: {card.priority}</span>
                      <span>Agent: {card.assignedAgent ?? "unassigned"}</span>
                      <span>Approval: {card.relatedApprovalGateId ?? "none"}</span>
                      <span>Slack: {card.lastSyncedToSlackAt ? `synced ${card.lastSyncedToSlackAt}` : "not synced"}</span>
                    </div>
                    <button className="secondary-button" onClick={() => syncKanbanCardToSlack(card.id).then(() => refreshCards(card.boardId)).catch((caught) => setError(caught instanceof Error ? caught.message : "Slack sync blocked."))} type="button">
                      Sync to Slack
                    </button>
                  </article>
                ))}
              </div>
            ))}
          </div>
        </section>

        <section className="mini-panel runtime-section">
          <h3>Recent Slack Records</h3>
          {messages.slice(0, 6).map((message) => (
            <article className="compact-record" key={message.id}>
              <strong>{message.messageType} / {message.status}</strong>
              <p>{message.preview}</p>
            </article>
          ))}
          {commands.slice(0, 6).map((command) => (
            <article className="compact-record" key={command.id}>
              <strong>{command.commandType.replace(/_/g, " ")} / {command.status}</strong>
              <p>{command.text}</p>
              {command.responseSummary && <p>{command.responseSummary}</p>}
            </article>
          ))}
          {messages.length === 0 && commands.length === 0 && <p className="meta-line">No Slack messages or commands recorded yet.</p>}
        </section>
      </div>
    </section>
  );
}
