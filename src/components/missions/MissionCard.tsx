import { CheckCircle2, CircleAlert, Play, Trash2 } from "lucide-react";
import type { Agent, Mission } from "../../types/mission";
import { formatDateTime } from "../../utils/time";

interface MissionCardProps {
  mission: Mission;
  agent?: Agent;
  selected: boolean;
  onSelect: (missionId: string) => void;
}

export function MissionCard({ mission, agent, selected, onSelect }: MissionCardProps) {
  const icon =
    mission.status === "completed" ? (
      <CheckCircle2 size={16} />
    ) : mission.status === "failed" || mission.status === "rejected" ? (
      <Trash2 size={16} />
    ) : mission.status === "running" ? (
      <Play size={16} />
    ) : (
      <CircleAlert size={16} />
    );

  return (
    <button
      className={`mission-card ${selected ? "selected" : ""}`}
      onClick={() => onSelect(mission.id)}
      type="button"
    >
      <div className="card-title-row">
        <span className="mission-icon">{icon}</span>
        <span className={`priority priority-${mission.priority}`}>{mission.priority}</span>
      </div>
      <h3>{mission.title}</h3>
      <p>{mission.description}</p>
      <div className="mission-footer">
        <span>{agent?.name ?? "Unassigned"}</span>
        <span>{mission.status}</span>
      </div>
      <div className="meta-line">Updated {formatDateTime(mission.updatedAt)}</div>
    </button>
  );
}
