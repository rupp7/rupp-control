import { Cable } from "lucide-react";

const integrations = [
  "Codex CLI Builder Agent",
  "Ollama Local Model Agent",
  "OpenClaw Remote Control",
  "n8n Workflow Engine",
  "News API / RSS Agent",
  "Shopify / Etsy / Printify Agent",
  "Finance Watcher Agent",
  "Local Agent Backend",
];

export function IntegrationsPanel() {
  return (
    <section className="panel integrations-panel">
      <div className="section-heading">
        <span className="eyebrow">Next Wiring</span>
        <h2>Integrations Coming Next</h2>
      </div>
      <div className="integration-grid">
        {integrations.map((integration) => (
          <div className="integration-chip" key={integration}>
            <Cable size={14} />
            {integration}
          </div>
        ))}
      </div>
    </section>
  );
}
