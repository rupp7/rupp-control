import { Cpu, SendHorizontal, Terminal } from "lucide-react";
import { useState } from "react";
import type { Agent, OperatorAssessment } from "../../types/mission";
import { OperatorAssessmentCard } from "./OperatorAssessmentCard";

interface OperatorConsoleProps {
  agents: Agent[];
  latestAssessment?: OperatorAssessment;
  alfonzoStatusLabel: string;
  alfonzoRouteDetail: string;
  onSubmitCommand: (command: string) => void;
  onTestAlfonzo: () => void;
  onAddSuggestedMission: (assessment: OperatorAssessment) => void;
}

export function OperatorConsole({
  agents,
  latestAssessment,
  alfonzoStatusLabel,
  alfonzoRouteDetail,
  onSubmitCommand,
  onTestAlfonzo,
  onAddSuggestedMission,
}: OperatorConsoleProps) {
  const [command, setCommand] = useState("");

  function submitCommand(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!command.trim()) return;
    onSubmitCommand(command);
    setCommand("");
  }

  return (
    <section className="panel operator-panel">
      <div className="operator-header">
        <div>
          <span className="eyebrow">Operations / Dev Console</span>
          <h2>Alfonzo Local Triage</h2>
        </div>
        <div>
          <p>Direct. Skeptical. Execution-focused. Profit-aware. Does not agree by default.</p>
          <p>{alfonzoStatusLabel}</p>
        </div>
      </div>
      <form className="operator-command" onSubmit={submitCommand}>
        <Terminal size={18} />
        <input
          value={command}
          onChange={(event) => setCommand(event.target.value)}
          placeholder="Secondary local triage. Use Command Center for the main Alfonzo workflow."
        />
        <button aria-label="Submit command" type="submit">
          <SendHorizontal size={18} />
        </button>
      </form>
      <div className="autonomous-actions">
        <button className="secondary-button" onClick={onTestAlfonzo} type="button">
          <Cpu size={15} />
          Test Alfonzo
        </button>
      </div>
      <div className="business-guardrail">
        {alfonzoRouteDetail}
      </div>
      {latestAssessment ? (
        <OperatorAssessmentCard
          assessment={latestAssessment}
          agents={agents}
          onAddMission={onAddSuggestedMission}
        />
      ) : (
        <div className="operator-standby">
          Awaiting command. Alfonzo will use Ollama when available and fall back to deterministic local triage when it is not.
        </div>
      )}
    </section>
  );
}
