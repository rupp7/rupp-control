import type { Mission, MissionStatus } from "../../types/mission";

interface MissionActionsProps {
  selectedMission?: Mission;
  onStatusChange: (missionId: string, status: MissionStatus) => void;
  onDelete: (missionId: string) => void;
}

export function MissionActions({ selectedMission, onStatusChange, onDelete }: MissionActionsProps) {
  const disabled = !selectedMission;

  return (
    <div className="mission-actions">
      <button disabled={disabled} onClick={() => selectedMission && onStatusChange(selectedMission.id, "running")}>
        Start
      </button>
      <button
        disabled={disabled}
        onClick={() => selectedMission && onStatusChange(selectedMission.id, "needs approval")}
      >
        Request Approval
      </button>
      <button disabled={disabled} onClick={() => selectedMission && onStatusChange(selectedMission.id, "approved")}>
        Approve
      </button>
      <button disabled={disabled} onClick={() => selectedMission && onStatusChange(selectedMission.id, "rejected")}>
        Reject
      </button>
      <button disabled={disabled} onClick={() => selectedMission && onStatusChange(selectedMission.id, "completed")}>
        Complete
      </button>
      <button disabled={disabled} onClick={() => selectedMission && onStatusChange(selectedMission.id, "failed")}>
        Fail
      </button>
      <button className="danger-button" disabled={disabled} onClick={() => selectedMission && onDelete(selectedMission.id)}>
        Delete
      </button>
    </div>
  );
}
