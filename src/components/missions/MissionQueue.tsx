import type { Agent, Mission, MissionStatus } from "../../types/mission";
import { MissionActions } from "./MissionActions";
import { MissionCard } from "./MissionCard";

interface MissionQueueProps {
  missions: Mission[];
  agents: Agent[];
  selectedMissionId?: string;
  onSelectMission: (missionId: string) => void;
  onStatusChange: (missionId: string, status: MissionStatus) => void;
  onDeleteMission: (missionId: string) => void;
}

export function MissionQueue({
  missions,
  agents,
  selectedMissionId,
  onSelectMission,
  onStatusChange,
  onDeleteMission,
}: MissionQueueProps) {
  const selectedMission = missions.find((mission) => mission.id === selectedMissionId);

  return (
    <section className="panel mission-panel">
      <div className="section-heading">
        <span className="eyebrow">Execution</span>
        <h2>Mission Queue</h2>
      </div>
      <MissionActions
        selectedMission={selectedMission}
        onStatusChange={onStatusChange}
        onDelete={onDeleteMission}
      />
      <div className="mission-list">
        {missions.length === 0 ? (
          <div className="empty-state">No missions queued. Give The Operator a target.</div>
        ) : (
          missions.map((mission) => (
            <MissionCard
              key={mission.id}
              mission={mission}
              agent={agents.find((agent) => agent.id === mission.assignedAgentId)}
              selected={mission.id === selectedMissionId}
              onSelect={onSelectMission}
            />
          ))
        )}
      </div>
    </section>
  );
}
