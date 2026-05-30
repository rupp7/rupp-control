import { useEffect, useMemo, useState } from "react";
import { AgentRegistry } from "./components/agents/AgentRegistry";
import { ApprovalPanel } from "./components/approvals/ApprovalPanel";
import { BusinessOpportunitiesPanel } from "./components/business/BusinessOpportunitiesPanel";
import { DoctrinePanel } from "./components/doctrine/DoctrinePanel";
import { DashboardGrid } from "./components/layout/DashboardGrid";
import { TopStatusBar } from "./components/layout/TopStatusBar";
import { ActivityLog } from "./components/logs/ActivityLog";
import { MemoryPanel } from "./components/memory/MemoryPanel";
import { MissionCreator } from "./components/missions/MissionCreator";
import { MissionQueue } from "./components/missions/MissionQueue";
import { OperatorConsole } from "./components/operator/OperatorConsole";
import { GuardrailsPanel } from "./components/system/GuardrailsPanel";
import { IntegrationsPanel } from "./components/system/IntegrationsPanel";
import { SystemStatusPanel } from "./components/system/SystemStatusPanel";
import { createSampleBusinessLeads } from "./data/sampleBusinessLeads";
import { seedAgents } from "./data/seedAgents";
import { getIntegrationHealth } from "./services";
import { checkBackendHealth, fetchBackendLeads, runBackendLocalBusinessScan } from "./services/backendClient";
import type { ServiceHealth } from "./services";
import type {
  ActivityLogEntry,
  Agent,
  AgentStatus,
  BusinessLead,
  MemoryNote,
  Mission,
  MissionStatus,
  OperatorAssessment,
} from "./types/mission";
import {
  clearMissionControlStorage,
  loadActivityLog,
  loadBusinessLeads,
  loadMemoryNotes,
  loadMissions,
  loadOperatorAssessments,
  saveActivityLog,
  saveBusinessLeads,
  saveMemoryNotes,
  saveMissions,
  saveOperatorAssessments,
} from "./utils/storage";
import { timestamp } from "./utils/time";
import "./styles/globals.css";

type MissionInput = Omit<Mission, "id" | "createdAt" | "updatedAt" | "status">;

const terminalStatuses: MissionStatus[] = ["completed", "failed", "rejected"];

function createInitialLog(): ActivityLogEntry[] {
  return [{
    id: crypto.randomUUID(),
    timestamp: timestamp(),
    message: "Mission Control initialized in local desktop mode. External agents are not connected.",
    tone: "info",
  }];
}

function createInitialMemory(): MemoryNote[] {
  return [{
    id: crypto.randomUUID(),
    timestamp: timestamp(),
    content: "Default doctrine: irreversible actions require explicit approval.",
  }];
}

function statusToAgentStatus(status: MissionStatus): AgentStatus {
  if (status === "running") return "running";
  if (status === "needs approval") return "needs approval";
  if (status === "completed") return "completed";
  if (status === "failed") return "failed";
  if (status === "queued" || status === "approved") return "queued";
  if (status === "rejected") return "blocked";
  return "idle";
}

function createLog(message: string, tone: ActivityLogEntry["tone"] = "info"): ActivityLogEntry {
  return {
    id: crypto.randomUUID(),
    timestamp: timestamp(),
    message,
    tone,
  };
}

function App() {
  const [missions, setMissions] = useState<Mission[]>(() => loadMissions());
  const [activityLog, setActivityLog] = useState<ActivityLogEntry[]>(() => loadActivityLog(createInitialLog()));
  const [memoryNotes, setMemoryNotes] = useState<MemoryNote[]>(() => loadMemoryNotes(createInitialMemory()));
  const [businessLeads, setBusinessLeads] = useState<BusinessLead[]>(() => loadBusinessLeads());
  const [operatorAssessments, setOperatorAssessments] = useState<OperatorAssessment[]>(() =>
    loadOperatorAssessments(),
  );
  const [backendHealth, setBackendHealth] = useState<ServiceHealth>({
    id: "local-agent-backend",
    label: "Local Agent Backend",
    status: "disconnected",
    detail: "Backend health has not been confirmed",
  });
  const [selectedMissionId, setSelectedMissionId] = useState<string>();
  const [currentTime, setCurrentTime] = useState(new Date());

  const latestAssessment = operatorAssessments[0];
  const systemStatus = useMemo(
    () =>
      getIntegrationHealth().map((service) =>
        service.id === "local-agent-backend" ? backendHealth : service,
      ),
    [backendHealth],
  );

  useEffect(() => {
    const interval = window.setInterval(() => setCurrentTime(new Date()), 1000);
    return () => window.clearInterval(interval);
  }, []);

  useEffect(() => {
    saveMissions(missions);
  }, [missions]);

  useEffect(() => {
    saveActivityLog(activityLog);
  }, [activityLog]);

  useEffect(() => {
    saveMemoryNotes(memoryNotes);
  }, [memoryNotes]);

  useEffect(() => {
    saveBusinessLeads(businessLeads);
  }, [businessLeads]);

  useEffect(() => {
    saveOperatorAssessments(operatorAssessments);
  }, [operatorAssessments]);

  const agents = useMemo<Agent[]>(() => {
    return seedAgents.map((agent) => {
      const relevantMissions = missions
        .filter((mission) => mission.assignedAgentId === agent.id)
        .sort((a, b) => new Date(b.updatedAt).getTime() - new Date(a.updatedAt).getTime());
      const activeMission = relevantMissions.find((mission) => !terminalStatuses.includes(mission.status));
      const latestMission = relevantMissions[0];

      return {
        ...agent,
        status: activeMission ? statusToAgentStatus(activeMission.status) : "idle",
        currentMission: activeMission?.title,
        lastActivity: latestMission?.updatedAt ?? agent.lastActivity,
      };
    });
  }, [missions]);

  const activeMissions = missions.filter((mission) => !terminalStatuses.includes(mission.status)).length;
  const approvalCount = missions.filter(
    (mission) => mission.requiresApproval || mission.status === "needs approval",
  ).length;
  const runningCount = missions.filter((mission) => mission.status === "running").length;

  function addMission(input: MissionInput, source = "Manual tasking") {
    const now = timestamp();
    const mission: Mission = {
      ...input,
      id: crypto.randomUUID(),
      status: input.requiresApproval ? "needs approval" : "queued",
      createdAt: now,
      updatedAt: now,
    };
    const agent = agents.find((candidate) => candidate.id === mission.assignedAgentId);

    setMissions((current) => [mission, ...current]);
    setSelectedMissionId(mission.id);
    setActivityLog((current) => [
      createLog(`${source}: "${mission.title}" assigned to ${agent?.name ?? "unknown agent"}.`, "success"),
      ...current,
    ]);
  }

  function updateMissionStatus(missionId: string, status: MissionStatus) {
    const now = timestamp();
    const mission = missions.find((candidate) => candidate.id === missionId);
    if (!mission) return;

    setMissions((current) =>
      current.map((candidate) =>
        candidate.id === missionId
          ? {
              ...candidate,
              status,
              updatedAt: now,
            }
          : candidate,
      ),
    );
    setActivityLog((current) => [
      createLog(`Mission "${mission.title}" moved to ${status}.`, status === "failed" ? "danger" : "info"),
      ...current,
    ]);
  }

  function deleteMission(missionId: string) {
    const mission = missions.find((candidate) => candidate.id === missionId);
    if (!mission) return;

    setMissions((current) => current.filter((candidate) => candidate.id !== missionId));
    setSelectedMissionId((current) => (current === missionId ? undefined : current));
    setActivityLog((current) => [createLog(`Mission "${mission.title}" deleted from local queue.`, "warning"), ...current]);
  }

  function addMemoryNote(content: string) {
    setMemoryNotes((current) => [
      {
        id: crypto.randomUUID(),
        timestamp: timestamp(),
        content,
      },
      ...current,
    ]);
    setActivityLog((current) => [createLog("Memory note added to local decisions.", "success"), ...current]);
  }

  function handleAssessment(assessment: OperatorAssessment) {
    setOperatorAssessments((current) => [assessment, ...current]);
    setActivityLog((current) => [
      createLog(`Alfonzo assessed command: "${assessment.command}".`, "info"),
      ...current,
    ]);
  }

  function addSuggestedMission(assessment: OperatorAssessment) {
    addMission(assessment.suggestedMission, "Alfonzo suggestion");
  }

  function createLocalBusinessScanMission() {
    const now = timestamp();
    const workflowMissions: MissionInput[] = [
      {
        title: "Scout local businesses for web and social opportunities",
        description: "Find local businesses that may need social media marketing, web design, local SEO, automation, or web services.",
        priority: "high",
        assignedAgentId: "local-business-scout",
        category: "local_business",
        requiresApproval: false,
      },
      {
        title: "Audit lead websites for conversion and SEO weaknesses",
        description: "Review sample lead websites for outdated design, missing calls to action, weak mobile experience, poor SEO basics, and unclear services.",
        priority: "medium",
        assignedAgentId: "web-audit",
        category: "local_business",
        requiresApproval: false,
      },
      {
        title: "Audit public social presence for lead quality",
        description: "Review public social signals for posting consistency, branding quality, engagement weakness, missing platforms, and poor content strategy.",
        priority: "medium",
        assignedAgentId: "social-audit",
        category: "local_business",
        requiresApproval: false,
      },
      {
        title: "Convert weaknesses into service offers",
        description: "Create practical offers such as website refresh, social media package, local SEO package, automation package, review funnel, or lead capture funnel.",
        priority: "medium",
        assignedAgentId: "offer-strategy",
        category: "local_business",
        requiresApproval: false,
      },
      {
        title: "Draft personalized outreach for qualified leads",
        description: "Draft email or DM outreach only. Do not send, schedule, or queue external messages without explicit approval.",
        priority: "medium",
        assignedAgentId: "outreach",
        category: "local_business",
        requiresApproval: false,
      },
      {
        title: "Approval gate before Mail Agent sends outreach",
        description: "Human approval is required before Mail Agent sends any email or message to a lead.",
        priority: "critical",
        assignedAgentId: "mail",
        category: "local_business",
        requiresApproval: true,
      },
    ];

    workflowMissions.forEach((mission) => addMission(mission, "Alfonzo workflow"));
    setBusinessLeads((current) => {
      if (current.length > 0) return current;
      return createSampleBusinessLeads(now);
    });
    setActivityLog((current) => [
      createLog("Local Business Opportunity Scanner staged sample leads for local review.", "success"),
      ...current,
    ]);
  }

  async function testBackendHealth() {
    try {
      const connected = await checkBackendHealth();
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: connected ? "connected" : "disconnected",
        detail: connected ? "FastAPI backend responded on 127.0.0.1:8765" : "Backend returned an unexpected status",
      });
      setActivityLog((current) => [
        createLog(
          connected ? "Local backend health check passed." : "Local backend health check returned an unexpected status.",
          connected ? "success" : "warning",
        ),
        ...current,
      ]);
    } catch {
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "disconnected",
        detail: "FastAPI backend is offline or unreachable at 127.0.0.1:8765",
      });
      setActivityLog((current) => [
        createLog("Local backend health check failed. Frontend remains in local-only mode.", "warning"),
        ...current,
      ]);
    }
  }

  async function triggerBackendBusinessScan() {
    try {
      const workflowRun = await runBackendLocalBusinessScan();
      const backendLeads = await fetchBackendLeads();
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "connected",
        detail: "FastAPI backend responded on 127.0.0.1:8765",
      });
      setBusinessLeads((current) => {
        const currentIds = new Set(current.map((lead) => lead.id));
        const newLeads = backendLeads.filter((lead) => !currentIds.has(lead.id));
        return [...newLeads, ...current];
      });
      setActivityLog((current) => [
        ...workflowRun.logs.map((log) => ({ ...log, message: `[Backend] ${log.message}` })),
        createLog(`Backend workflow "${workflowRun.workflowName}" completed with placeholder leads.`, "success"),
        ...current,
      ]);
    } catch {
      setBackendHealth({
        id: "local-agent-backend",
        label: "Local Agent Backend",
        status: "disconnected",
        detail: "FastAPI backend is offline or unreachable at 127.0.0.1:8765",
      });
      setActivityLog((current) => [
        createLog("Backend local business scan could not run. Start the backend or use the local sample scan.", "warning"),
        ...current,
      ]);
    }
  }

  function createOutreachDraft(leadId: string) {
    const now = timestamp();
    const lead = businessLeads.find((candidate) => candidate.id === leadId);
    if (!lead) return;

    setBusinessLeads((current) =>
      current.map((candidate) =>
        candidate.id === leadId
          ? {
              ...candidate,
              status: "outreach_drafted",
              assignedAgent: "Outreach Agent",
              approvalRequirement: "approval_required_before_contact",
              updatedAt: now,
              outreachDraft: {
                id: crypto.randomUUID(),
                leadId,
                subject: `Quick idea for ${candidate.businessName}`,
                body: `Hi ${candidate.businessName} team - I noticed a few opportunities around ${candidate.weaknesses[0].toLowerCase()}. A practical first step would be ${candidate.suggestedOffer.toLowerCase()} This is a draft only and cannot be sent without approval.`,
                status: "awaiting_approval",
                approvalRequirement: "approval_required_before_contact",
                createdAt: now,
                updatedAt: now,
              },
            }
          : candidate,
      ),
    );
    setActivityLog((current) => [
      createLog(`Outreach draft created locally for "${lead.businessName}". Sending remains approval-gated.`, "warning"),
      ...current,
    ]);
  }

  function resetLocalData() {
    clearMissionControlStorage();
    setMissions([]);
    setSelectedMissionId(undefined);
    setOperatorAssessments([]);
    setBusinessLeads([]);
    setMemoryNotes(createInitialMemory());
    setActivityLog([
      createLog("Local Mission Control data was cleared. Fresh local state initialized.", "warning"),
      ...createInitialLog(),
    ]);
  }

  return (
    <div className="app-shell">
      <TopStatusBar
        activeCount={activeMissions}
        approvalCount={approvalCount}
        runningCount={runningCount}
        currentTime={currentTime}
      />
      <DashboardGrid>
        <OperatorConsole
          agents={agents}
          missions={missions}
          memoryNotes={memoryNotes}
          systemStatus={systemStatus}
          latestAssessment={latestAssessment}
          onAssessment={handleAssessment}
          onAddSuggestedMission={addSuggestedMission}
        />
        <MissionQueue
          missions={missions}
          agents={agents}
          selectedMissionId={selectedMissionId}
          onSelectMission={setSelectedMissionId}
          onStatusChange={updateMissionStatus}
          onDeleteMission={deleteMission}
        />
        <MissionCreator agents={agents} onCreateMission={addMission} />
        <BusinessOpportunitiesPanel
          leads={businessLeads}
          onCreateScannerMission={createLocalBusinessScanMission}
          onTriggerBackendScan={triggerBackendBusinessScan}
          onCreateOutreachDraft={createOutreachDraft}
        />
        <AgentRegistry agents={agents} />
        <ApprovalPanel
          missions={missions}
          agents={agents}
          onApprove={(missionId) => updateMissionStatus(missionId, "approved")}
          onReject={(missionId) => updateMissionStatus(missionId, "rejected")}
        />
        <ActivityLog entries={activityLog} />
        <MemoryPanel notes={memoryNotes} onAddNote={addMemoryNote} />
        <SystemStatusPanel serviceHealth={systemStatus} onCheckBackend={testBackendHealth} />
        <GuardrailsPanel onResetLocalData={resetLocalData} />
        <DoctrinePanel />
        <IntegrationsPanel />
      </DashboardGrid>
    </div>
  );
}

export default App;
