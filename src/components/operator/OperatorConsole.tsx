import { SendHorizontal, Terminal } from "lucide-react";
import { useState } from "react";
import type { Agent, OperatorAssessment } from "../../types/mission";
import { assessOperatorCommand } from "../../utils/operator";
import { OperatorAssessmentCard } from "./OperatorAssessmentCard";

interface OperatorConsoleProps {
  agents: Agent[];
  latestAssessment?: OperatorAssessment;
  onAssessment: (assessment: OperatorAssessment) => void;
  onAddSuggestedMission: (assessment: OperatorAssessment) => void;
}

export function OperatorConsole({
  agents,
  latestAssessment,
  onAssessment,
  onAddSuggestedMission,
}: OperatorConsoleProps) {
  const [command, setCommand] = useState("");

  function submitCommand(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!command.trim()) return;
    onAssessment(assessOperatorCommand(command, agents));
    setCommand("");
  }

  return (
    <section className="panel operator-panel">
      <div className="operator-header">
        <div>
          <span className="eyebrow">Boss Console</span>
          <h2>The Operator</h2>
        </div>
        <p>Direct. Skeptical. Execution-focused. Profit-aware. Does not agree by default.</p>
      </div>
      <form className="operator-command" onSubmit={submitCommand}>
        <Terminal size={18} />
        <input
          value={command}
          onChange={(event) => setCommand(event.target.value)}
          placeholder="State the objective. The Operator will convert it into a local mission draft."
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
          Awaiting command. No external AI is connected; assessments are local rule-based triage.
        </div>
      )}
    </section>
  );
}
