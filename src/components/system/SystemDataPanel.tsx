import { Database, Download, RefreshCcw, ShieldAlert, Trash2 } from "lucide-react";
import { useState } from "react";
import type { BackupResponse, DatabaseStatus, IntegrityCheckResponse } from "../../types/mission";

interface SystemDataPanelProps {
  databaseStatus?: DatabaseStatus;
  integrityCheck?: IntegrityCheckResponse;
  lastBackup?: BackupResponse;
  onRefresh: () => void;
  onExport: () => void;
  onBackup: () => void;
  onReset: (confirmation: string) => void;
}

export function SystemDataPanel({
  databaseStatus,
  integrityCheck,
  lastBackup,
  onRefresh,
  onExport,
  onBackup,
  onReset,
}: SystemDataPanelProps) {
  const [confirmation, setConfirmation] = useState("");

  return (
    <section className="panel system-data-panel">
      <div className="section-heading status-heading">
        <div>
          <span className="eyebrow">Persistence</span>
          <h2>System Data</h2>
        </div>
        <div className="feedback-row">
          <button className="secondary-button" onClick={onRefresh} type="button">
            <RefreshCcw size={15} />
            Refresh
          </button>
          <button className="secondary-button" onClick={onExport} type="button">
            <Download size={15} />
            Export
          </button>
          <button className="secondary-button" onClick={onBackup} type="button">
            <Database size={15} />
            Backup
          </button>
        </div>
      </div>

      <div className="runtime-grid">
        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Database Status</h3>
            <Database size={15} />
          </div>
          <div className="lead-meta-grid">
            <span>Connected: {databaseStatus?.databaseConnected ? "yes" : "no"}</span>
            <span>Schema: {databaseStatus?.schemaVersion ?? "n/a"}</span>
            <span>Tables: {databaseStatus?.tableCount ?? 0}</span>
            <span>Size: {databaseStatus ? `${Math.round(databaseStatus.databaseSizeBytes / 1024)} KB` : "n/a"}</span>
          </div>
          <p>{databaseStatus?.databasePath ?? "Backend database status unavailable."}</p>
          {databaseStatus?.warnings.map((warning) => <p className="warning-line" key={warning}>{warning}</p>)}
          {lastBackup && (
            <p className="meta-line">
              Last backup: {lastBackup.createdAt} / {lastBackup.backupPath}
            </p>
          )}
        </section>

        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Migrations / Counts</h3>
            <span className="eyebrow">{databaseStatus?.appliedMigrations.length ?? 0} applied</span>
          </div>
          {databaseStatus?.appliedMigrations.slice(0, 6).map((migration) => (
            <p key={migration.id}>{migration.id}. {migration.name}</p>
          ))}
          {databaseStatus?.pendingMigrations.length ? (
            databaseStatus.pendingMigrations.map((migration) => <p className="warning-line" key={migration}>{migration}</p>)
          ) : (
            <p className="meta-line">No pending migrations.</p>
          )}
          {Object.entries(databaseStatus?.recordCounts ?? {}).slice(0, 10).map(([table, count]) => (
            <div className="status-row" key={table}>
              <span>{table}</span>
              <strong>{count}</strong>
            </div>
          ))}
        </section>

        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Integrity</h3>
            <ShieldAlert size={15} />
          </div>
          <div className="lead-meta-grid">
            <span>Status: {integrityCheck?.summaryStatus ?? "n/a"}</span>
            <span>Orphaned steps: {integrityCheck?.orphanedMissionSteps.length ?? 0}</span>
            <span>Orphaned gates: {integrityCheck?.orphanedApprovalGates.length ?? 0}</span>
            <span>Missing defaults: {integrityCheck?.missingRequiredDefaults.length ?? 0}</span>
          </div>
          {integrityCheck?.warnings.length ? (
            integrityCheck.warnings.map((warning) => <p className="warning-line" key={warning}>{warning}</p>)
          ) : (
            <p className="meta-line">No integrity warnings reported.</p>
          )}
        </section>

        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Reset Backend Data</h3>
            <Trash2 size={15} />
          </div>
          <p className="warning-line">
            This wipes persisted backend operational data, then reseeds defaults. A backup is created first.
          </p>
          <label className="settings-row">
            Type the confirmation string
            <input
              value={confirmation}
              onChange={(event) => setConfirmation(event.target.value)}
              placeholder="RESET MISSION CONTROL LOCAL DATA"
            />
          </label>
          <button
            className="danger-button reset-data-button"
            disabled={confirmation !== "RESET MISSION CONTROL LOCAL DATA"}
            onClick={() => {
              onReset(confirmation);
              setConfirmation("");
            }}
            type="button"
          >
            <Trash2 size={15} />
            Reset Persisted Backend Data
          </button>
        </section>
      </div>
    </section>
  );
}
