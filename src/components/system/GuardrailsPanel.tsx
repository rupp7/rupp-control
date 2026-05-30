import { LockKeyhole, Trash2 } from "lucide-react";

const guardrails = [
  "No trades executed without approval",
  "No store listings posted without approval",
  "No emails/messages sent without approval",
  "No file deletion without approval",
  "No paid API usage without approval",
];

interface GuardrailsPanelProps {
  onResetLocalData: () => void;
}

export function GuardrailsPanel({ onResetLocalData }: GuardrailsPanelProps) {
  function confirmReset() {
    const confirmed = window.confirm(
      "Clear all local Mission Control data? This removes missions, logs, memory notes, Alfonzo assessments, and business leads from localStorage.",
    );

    if (confirmed) {
      onResetLocalData();
    }
  }

  return (
    <section className="panel guardrails-panel">
      <div className="section-heading">
        <span className="eyebrow">Danger Zone</span>
        <h2>Guardrails</h2>
      </div>
      <div className="guardrail-list">
        {guardrails.map((guardrail) => (
          <div className="guardrail-item" key={guardrail}>
            <LockKeyhole size={15} />
            <span>{guardrail}</span>
          </div>
        ))}
      </div>
      <div className="local-data-reset">
        <div>
          <span className="eyebrow">Local Storage</span>
          <p>Clear persisted missions, logs, memory notes, Alfonzo assessments, and business leads.</p>
        </div>
        <button className="danger-button reset-data-button" onClick={confirmReset} type="button">
          <Trash2 size={15} />
          Reset Local Data
        </button>
      </div>
    </section>
  );
}
