import { ClipboardList, Mail, MailCheck, MailPlus, ShieldAlert } from "lucide-react";
import { useState } from "react";
import type { AdminTask, ApprovalGate, MailDraft, MailMessageSummary, MailProviderStatus, MailWorkflowRun } from "../../types/mission";
import { formatDateTime } from "../../utils/time";

interface MailAdminPanelProps {
  providerStatus?: MailProviderStatus;
  messages: MailMessageSummary[];
  drafts: MailDraft[];
  tasks: AdminTask[];
  approvalGates: ApprovalGate[];
  latestRun?: MailWorkflowRun;
  onConnectGmail: () => void;
  onRefreshGmail: () => void;
  onTestGmail: () => void;
  onDisconnectGmail: () => void;
  onFetchGmail: () => void;
  onImportSamples: () => void;
  onCreateDraft: (input: { to: string; subject: string; body: string }) => void;
  onCreateGmailDraft: (draftId: string) => void;
  onCreateTask: (input: { title: string; description: string }) => void;
  onRunReview: () => void;
  onRequestSendApproval: (draftId: string) => void;
  onSendApproved: (draftId: string) => void;
}

export function MailAdminPanel({
  providerStatus,
  messages,
  drafts,
  tasks,
  approvalGates,
  latestRun,
  onConnectGmail,
  onRefreshGmail,
  onTestGmail,
  onDisconnectGmail,
  onFetchGmail,
  onImportSamples,
  onCreateDraft,
  onCreateGmailDraft,
  onCreateTask,
  onRunReview,
  onRequestSendApproval,
  onSendApproved,
}: MailAdminPanelProps) {
  const [draftTo, setDraftTo] = useState("");
  const [draftSubject, setDraftSubject] = useState("");
  const [draftBody, setDraftBody] = useState("");
  const [taskTitle, setTaskTitle] = useState("");
  const [taskDescription, setTaskDescription] = useState("");
  const gatesById = new Map(approvalGates.map((gate) => [gate.id, gate]));

  function submitDraft(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!draftTo.trim() || !draftSubject.trim() || !draftBody.trim()) return;
    onCreateDraft({ to: draftTo.trim(), subject: draftSubject.trim(), body: draftBody.trim() });
    setDraftTo("");
    setDraftSubject("");
    setDraftBody("");
  }

  function submitTask(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!taskTitle.trim() || !taskDescription.trim()) return;
    onCreateTask({ title: taskTitle.trim(), description: taskDescription.trim() });
    setTaskTitle("");
    setTaskDescription("");
  }

  return (
    <section className="panel mail-admin-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">Division / Mail</span>
          <h2>Mail / Admin</h2>
        </div>
        <span className={`status-pill status-${providerStatus?.status === "connected" ? "completed" : "queued"}`}>
          {providerStatus?.status?.replace(/_/g, " ") ?? "unknown"}
        </span>
      </div>
      <p className="section-purpose">
        Draft-first admin workflow. Gmail can be connected for limited recent message reads and draft creation. Sending, forwarding, archiving, labeling, and deletion are blocked unless explicitly approval-gated and implemented.
      </p>

      <div className="command-summary-grid">
        <article className="mini-panel">
          <div className="card-title-row"><h3>Provider</h3><MailCheck size={15} /></div>
          <div className="lead-meta-grid">
            <span>Provider: {providerStatus?.provider ?? "gmail"}</span>
            <span>Account: {providerStatus?.connectedEmail ?? "not connected"}</span>
            <span>Scopes: {providerStatus?.scopes?.length ? providerStatus.scopes.join(", ") : "none"}</span>
            <span>Checked: {providerStatus?.lastCheckedAt ? formatDateTime(providerStatus.lastCheckedAt) : "never"}</span>
          </div>
          <p className="warning-line"><ShieldAlert size={13} />{providerStatus?.notes ?? "Mail provider is not configured."}</p>
          <div className="button-row">
            <button onClick={onConnectGmail} type="button">Connect Gmail</button>
            <button onClick={onRefreshGmail} type="button">Refresh</button>
            <button onClick={onTestGmail} type="button">Test</button>
            <button onClick={onDisconnectGmail} type="button">Disconnect</button>
          </div>
        </article>

        <article className="mini-panel">
          <div className="card-title-row"><h3>Workflow</h3><ClipboardList size={15} /></div>
          <p>{latestRun?.summary ?? "Run Mail/Admin Review to create local tasks and draft-only replies from sample/manual mail summaries."}</p>
          <div className="button-row">
            <button className="primary-button" onClick={onRunReview} type="button">Run Mail/Admin Review</button>
            <button onClick={onFetchGmail} type="button">Fetch Recent Gmail</button>
            <button onClick={onImportSamples} type="button">Import Sample Messages</button>
          </div>
        </article>
      </div>

      <div className="intelligence-subgrid">
        <section className="mini-panel">
          <div className="card-title-row"><h3>Message Summaries</h3><Mail size={15} /></div>
          {messages.length === 0 ? <p className="meta-line">No message summaries yet.</p> : messages.slice(0, 6).map((message) => (
            <article className="compact-record" key={message.id}>
              <strong>{message.subject}</strong>
              <p>{message.summary || message.snippet}</p>
              <div className="tag-cloud">
                <span>{message.sourceType ?? "manual"}</span>
                <span>{message.importance}</span>
                <span>{message.category}</span>
                <span>{message.actionRequired ? "action required" : "no action"}</span>
                {message.providerMessageId ? <span>gmail id</span> : null}
              </div>
            </article>
          ))}
        </section>

        <section className="mini-panel">
          <div className="card-title-row"><h3>Local Drafts</h3><MailPlus size={15} /></div>
          <form className="compact-form" onSubmit={submitDraft}>
            <input value={draftTo} onChange={(event) => setDraftTo(event.target.value)} placeholder="To" />
            <input value={draftSubject} onChange={(event) => setDraftSubject(event.target.value)} placeholder="Subject" />
            <textarea value={draftBody} onChange={(event) => setDraftBody(event.target.value)} placeholder="Draft body" />
            <button type="submit">Create Local Draft</button>
          </form>
          {drafts.slice(0, 6).map((draft) => {
            const gate = draft.approvalGateId ? gatesById.get(draft.approvalGateId) : undefined;
            return (
              <article className="compact-record" key={draft.id}>
                <strong>{draft.subject}</strong>
                <p>To: {draft.to}</p>
                <p>{draft.body}</p>
                <div className="tag-cloud">
                  <span>{draft.status.replace(/_/g, " ")}</span>
                  <span>{gate ? `approval ${gate.status}` : "approval not requested"}</span>
                  <span>{draft.providerDraftId ?? "local only"}</span>
                </div>
                <div className="button-row">
                  <button onClick={() => onCreateGmailDraft(draft.id)} type="button">Create Gmail Draft</button>
                  <button onClick={() => onRequestSendApproval(draft.id)} type="button">Request Send Approval</button>
                  <button onClick={() => onSendApproved(draft.id)} type="button">Send Approved</button>
                </div>
              </article>
            );
          })}
        </section>

        <section className="mini-panel">
          <div className="card-title-row"><h3>Admin Tasks</h3><ClipboardList size={15} /></div>
          <form className="compact-form" onSubmit={submitTask}>
            <input value={taskTitle} onChange={(event) => setTaskTitle(event.target.value)} placeholder="Task title" />
            <textarea value={taskDescription} onChange={(event) => setTaskDescription(event.target.value)} placeholder="Task description" />
            <button type="submit">Create Admin Task</button>
          </form>
          {tasks.slice(0, 8).map((task) => (
            <article className="compact-record" key={task.id}>
              <strong>{task.title}</strong>
              <p>{task.description}</p>
              <div className="tag-cloud">
                <span>{task.priority}</span>
                <span>{String(task.category).replace(/_/g, " ")}</span>
                <span>{String(task.status).replace(/_/g, " ")}</span>
                <span>{task.assignedAgent}</span>
              </div>
            </article>
          ))}
        </section>
      </div>
    </section>
  );
}
