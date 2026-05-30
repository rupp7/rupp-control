import { useEffect, useMemo, useState } from "react";
import { AgentRegistry } from "./components/agents/AgentRegistry";
import { ApprovalPanel } from "./components/approvals/ApprovalPanel";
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
import { seedAgents } from "./data/seedAgents";
import type {
  ActivityLogEntry,
  Agent,
  AgentStatus,
  MemoryNote,
  Mission,
  MissionStatus,
  OperatorAssessment,
} from "./types/mission";
import {
  clearMissionControlStorage,
  loadActivityLog,
  loadMemoryNotes,
  loadMissions,
  loadOperatorAssessments,
  saveActivityLog,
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
  const [operatorAssessments, setOperatorAssessments] = useState<OperatorAssessment[]>(() =>
    loadOperatorAssessments(),
  );
  const [selectedMissionId, setSelectedMissionId] = useState<string>();
  const [currentTime, setCurrentTime] = useState(new Date());

  const latestAssessment = operatorAssessments[0];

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
      createLog(`The Operator assessed command: "${assessment.command}".`, "info"),
      ...current,
    ]);
  }

  function addSuggestedMission(assessment: OperatorAssessment) {
    addMission(assessment.suggestedMission, "Operator suggestion");
  }

  function resetLocalData() {
    clearMissionControlStorage();
    setMissions([]);
    setSelectedMissionId(undefined);
    setOperatorAssessments([]);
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
        <AgentRegistry agents={agents} />
        <ApprovalPanel
          missions={missions}
          agents={agents}
          onApprove={(missionId) => updateMissionStatus(missionId, "approved")}
          onReject={(missionId) => updateMissionStatus(missionId, "rejected")}
        />
        <ActivityLog entries={activityLog} />
        <MemoryPanel notes={memoryNotes} onAddNote={addMemoryNote} />
        <SystemStatusPanel />
        <GuardrailsPanel onResetLocalData={resetLocalData} />
        <IntegrationsPanel />
      </DashboardGrid>
    </div>
  );
}

export default App;
