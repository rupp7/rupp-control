import { SendHorizontal, Terminal } from "lucide-react";
import { useState } from "react";
import { assessOperatorCommand } from "../../services/operator";
import type { ServiceHealth } from "../../services";
import type { Agent, MemoryNote, Mission, OperatorAssessment } from "../../types/mission";
import { OperatorAssessmentCard } from "./OperatorAssessmentCard";

interface OperatorConsoleProps {
  agents: Agent[];
  missions: Mission[];
  memoryNotes: MemoryNote[];
  systemStatus: ServiceHealth[];
  latestAssessment?: OperatorAssessment;
  onAssessment: (assessment: OperatorAssessment) => void;
  onAddSuggestedMission: (assessment: OperatorAssessment) => void;
}

export function OperatorConsole({
  agents,
  missions,
  memoryNotes,
  systemStatus,
  latestAssessment,
  onAssessment,
  onAddSuggestedMission,
}: OperatorConsoleProps) {
  const [command, setCommand] = useState("");

  function submitCommand(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!command.trim()) return;
    onAssessment(
      assessOperatorCommand({
        userCommand: command,
        currentMissions: missions,
        currentAgents: agents,
        memoryNotes,
        systemStatus,
      }),
    );
    setCommand("");
  }

  return (
    <section className="panel operator-panel">
      <div className="operator-header">
        <div>
          <span className="eyebrow">Boss Console</span>
          <h2>Alfonzo - Boss Agent</h2>
        </div>
        <p>Direct. Skeptical. Execution-focused. Profit-aware. Does not agree by default.</p>
      </div>
      <form className="operator-command" onSubmit={submitCommand}>
        <Terminal size={18} />
        <input
          value={command}
          onChange={(event) => setCommand(event.target.value)}
          placeholder="State the objective. Alfonzo will convert it into local missions and delegate."
        />
        <button aria-label="Submit command" type="submit">
          <SendHorizontal size={18} />
        </button>
      </form>
      {latestAssessment ? (
        <OperatorAssessmentCard
          assessment={latestAssessment}
          agents={agents}
          onAddMission={onAddSuggestedMission}
        />
      ) : (
        <div className="operator-standby">
          Awaiting command. No external AI is connected; Alfonzo is running local rule-based triage.
        </div>
      )}
    </section>
  );
}
