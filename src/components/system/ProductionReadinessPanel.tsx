import { useEffect, useState } from "react";
import { RefreshCw, Rocket, ShieldCheck, TriangleAlert } from "lucide-react";
import { fetchProductionReadiness } from "../../services/backendClient";
import type { ProductionReadinessStatus } from "../../types/mission";

const readinessItems: Array<{ key: keyof ProductionReadinessStatus; label: string }> = [
  { key: "backendHealthy", label: "Backend healthy" },
  { key: "databaseHealthy", label: "Database healthy" },
  { key: "migrationsCurrent", label: "Migrations current" },
  { key: "openAIConfigured", label: "OpenAI configured" },
  { key: "costGovernanceConfigured", label: "Cost governance configured" },
  { key: "gmailConfigured", label: "Gmail readiness" },
  { key: "slackConfigured", label: "Slack readiness" },
  { key: "approvalConsoleReady", label: "Approval Console ready" },
  { key: "secretsSafe", label: "Secrets safe" },
  { key: "localRuntimePathsIgnored", label: "Runtime paths ignored" },
];

export function ProductionReadinessPanel() {
  const [readiness, setReadiness] = useState<ProductionReadinessStatus | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    void refresh();
  }, []);

  async function refresh() {
    setLoading(true);
    setError(null);
    try {
      setReadiness(await fetchProductionReadiness());
    } catch (caught) {
      setError(caught instanceof Error ? caught.message : "Unable to load production readiness.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="panel production-readiness-panel">
      <div className="section-heading">
        <div>
          <span className="eyebrow">Production Readiness</span>
          <h2>Local Production Checklist</h2>
        </div>
        <button className="secondary-button" type="button" onClick={refresh} disabled={loading}>
          <RefreshCw size={15} />
          Refresh
        </button>
      </div>

      <p className="section-purpose">
        Read-only readiness checks for hosting preparation, Slack/Gmail/OpenAI setup, local database safety, and operator blockers. This does not enable unsafe actions.
      </p>
      {error && <p className="error-text">{error}</p>}

      <div className="command-summary-grid">
        <article className="mini-panel">
          <strong>{readiness?.liveOperationsMode?.replace(/_/g, " ") ?? "loading"}</strong>
          <p>Live operations mode</p>
        </article>
        <article className="mini-panel">
          <strong>{readiness?.deploymentBlockers.length ?? 0}</strong>
          <p>Deployment blockers</p>
        </article>
        <article className="mini-panel">
          <strong>{readiness?.unresolvedCriticalWarnings.length ?? 0}</strong>
          <p>Warnings</p>
        </article>
      </div>

      <div className="readiness-checklist">
        {readinessItems.map((item) => {
          const ready = Boolean(readiness?.[item.key]);
          return (
            <div className="readiness-row" key={item.key}>
              <span className={`status-dot ${ready ? "status-online" : "status-warning"}`} />
              <span>{item.label}</span>
              <strong>{ready ? "ready" : "needs setup"}</strong>
            </div>
          );
        })}
      </div>

      <div className="runtime-grid">
        <article className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Blockers</h3>
            <TriangleAlert size={15} />
          </div>
          {(readiness?.deploymentBlockers ?? []).map((blocker) => <p key={blocker}>{blocker}</p>)}
          {readiness && readiness.deploymentBlockers.length === 0 && <p>No deployment blockers reported by local checks.</p>}
        </article>
        <article className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Next Steps</h3>
            <Rocket size={15} />
          </div>
          {(readiness?.recommendedNextSteps ?? []).map((step) => <p key={step}>{step}</p>)}
        </article>
        <article className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Safety</h3>
            <ShieldCheck size={15} />
          </div>
          <p>Secrets remain environment/keychain/local-file only; this panel never displays token values.</p>
          <p>Approval gates remain required for external, paid, destructive, send, publish, and trade actions.</p>
        </article>
      </div>
    </section>
  );
}
