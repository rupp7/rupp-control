import type {
  CostGovernanceSettings,
  CostGovernanceSettingsPatch,
  CostSummary,
  ModelPricingConfig,
  ModelRoleConfig,
  ModelRoleConfigPatch,
  OpenAIProviderStatus,
  OpenAIProviderSettingsPatch,
  RealDataSettings,
  RealDataSettingsPatch,
  UsageLedgerEntry,
} from "../../types/mission";

interface ModelCostControlCenterProps {
  openAIStatus?: OpenAIProviderStatus;
  modelRoles: ModelRoleConfig[];
  costSettings?: CostGovernanceSettings;
  costSummary?: CostSummary;
  usageLedger: UsageLedgerEntry[];
  pricingConfigs: ModelPricingConfig[];
  realDataSettings?: RealDataSettings;
  onPatchCostSettings: (patch: CostGovernanceSettingsPatch) => void;
  onPatchOpenAISettings: (patch: OpenAIProviderSettingsPatch) => void;
  onPatchModelRole: (roleId: string, patch: ModelRoleConfigPatch) => void;
  onPatchRealDataSettings: (patch: RealDataSettingsPatch) => void;
  onResetUsageLedger: () => void;
  onTestOpenAIProvider: () => void;
}

export function ModelCostControlCenter({
  openAIStatus,
  modelRoles,
  costSettings,
  costSummary,
  usageLedger,
  pricingConfigs,
  realDataSettings,
  onPatchCostSettings,
  onPatchOpenAISettings,
  onPatchModelRole,
  onPatchRealDataSettings,
  onResetUsageLedger,
  onTestOpenAIProvider,
}: ModelCostControlCenterProps) {
  return (
    <section className="panel execution-panel">
      <div className="section-heading runtime-heading">
        <div>
          <span className="eyebrow">Provider Governance</span>
          <h2>Model & Cost Control</h2>
        </div>
        <button onClick={onTestOpenAIProvider} type="button">Test OpenAI</button>
      </div>

      <div className="execution-grid">
        <article className="mini-panel">
          <div className="card-title-row">
            <h3>OpenAI Provider</h3>
            <span className={`status-pill ${openAIStatus?.status ?? "unknown"}`}>{openAIStatus?.status ?? "unknown"}</span>
          </div>
          <p>{openAIStatus?.detail ?? "OpenAI provider status has not loaded."}</p>
          <div className="lead-meta-grid">
            <span>API key: {openAIStatus?.apiKeyPresent ? "detected" : "not set"}</span>
            <span>Enabled: {openAIStatus?.enabled ? "yes" : "no"}</span>
            <span>Default: {openAIStatus?.defaultModel ?? "n/a"}</span>
            <span>Alfonzo: {openAIStatus?.alfonzoModel ?? "n/a"}</span>
            <span>Last test: {openAIStatus?.lastDurationMs ? `${openAIStatus.lastDurationMs}ms` : "not run"}</span>
            <span>Cost: {openAIStatus?.estimatedCostUsd == null ? "unknown" : `$${openAIStatus.estimatedCostUsd.toFixed(6)}`}</span>
          </div>
          <div className="feedback-row">
            <button onClick={() => onPatchOpenAISettings({ enabled: !openAIStatus?.enabled })} type="button">
              {openAIStatus?.enabled ? "Disable OpenAI" : "Enable OpenAI"}
            </button>
            <button onClick={() => onPatchOpenAISettings({ allowCloudForAlfonzo: true, allowCloudForCritic: true })} type="button">
              Allow Alfonzo/Critic Cloud
            </button>
          </div>
        </article>

        <article className="mini-panel settings-section">
          <div className="card-title-row">
            <h3>Cost Governance</h3>
            <span className="eyebrow">{costSettings?.enabled ? "enabled" : "disabled"}</span>
          </div>
          {costSettings && (
            <div className="settings-grid">
              <label className="settings-row">Daily budget<input type="number" value={costSettings.dailyBudgetUsd} onChange={(event) => onPatchCostSettings({ dailyBudgetUsd: Number(event.target.value) })} /></label>
              <label className="settings-row">Monthly budget<input type="number" value={costSettings.monthlyBudgetUsd} onChange={(event) => onPatchCostSettings({ monthlyBudgetUsd: Number(event.target.value) })} /></label>
              <label className="settings-row">Per run<input type="number" value={costSettings.perRunBudgetUsd} onChange={(event) => onPatchCostSettings({ perRunBudgetUsd: Number(event.target.value) })} /></label>
              <label className="settings-row">Pause at %<input type="number" value={costSettings.pauseAtPercent} onChange={(event) => onPatchCostSettings({ pauseAtPercent: Number(event.target.value) })} /></label>
              <label className="toggle-row"><input type="checkbox" checked={costSettings.enabled} onChange={(event) => onPatchCostSettings({ enabled: event.target.checked })} />App-level cost checks</label>
              <label className="toggle-row"><input type="checkbox" checked={costSettings.hardStopWhenExceeded} onChange={(event) => onPatchCostSettings({ hardStopWhenExceeded: event.target.checked })} />Hard stop when exceeded</label>
            </div>
          )}
          <div className="lead-meta-grid">
            <span>Daily used: ${costSummary?.dailyEstimatedUsd.toFixed(6) ?? "0.000000"}</span>
            <span>Monthly used: ${costSummary?.monthlyEstimatedUsd.toFixed(6) ?? "0.000000"}</span>
            <span>Daily left: ${costSummary?.dailyRemainingUsd.toFixed(6) ?? "0.000000"}</span>
            <span>Monthly left: ${costSummary?.monthlyRemainingUsd.toFixed(6) ?? "0.000000"}</span>
          </div>
          {costSummary?.warnings.map((warning) => <p className="warning-line" key={warning}>{warning}</p>)}
          <button onClick={onResetUsageLedger} type="button">Reset Local Usage Ledger</button>
        </article>

        <article className="mini-panel settings-section">
          <div className="card-title-row">
            <h3>Real Data Mode</h3>
            <span className="eyebrow">{realDataSettings?.mode?.replace(/_/g, " ") ?? "unknown"}</span>
          </div>
          {realDataSettings && (
            <div className="settings-grid">
              <label className="settings-row">
                Mode
                <select value={realDataSettings.mode} onChange={(event) => onPatchRealDataSettings({ mode: event.target.value as RealDataSettings["mode"] })}>
                  <option value="placeholder_allowed">placeholder allowed</option>
                  <option value="real_preferred">real preferred</option>
                  <option value="real_only_when_configured">real only when configured</option>
                  <option value="no_placeholder">no placeholder</option>
                </select>
              </label>
              <label className="toggle-row"><input type="checkbox" checked={realDataSettings.allowSampleData} onChange={(event) => onPatchRealDataSettings({ allowSampleData: event.target.checked })} />Sample data</label>
              <label className="toggle-row"><input type="checkbox" checked={realDataSettings.allowPlaceholderLeads} onChange={(event) => onPatchRealDataSettings({ allowPlaceholderLeads: event.target.checked })} />Placeholder leads</label>
              <label className="toggle-row"><input type="checkbox" checked={realDataSettings.allowPlaceholderEcommerceIdeas} onChange={(event) => onPatchRealDataSettings({ allowPlaceholderEcommerceIdeas: event.target.checked })} />Placeholder E-Commerce ideas</label>
              <label className="toggle-row"><input type="checkbox" checked={realDataSettings.allowSampleMail} onChange={(event) => onPatchRealDataSettings({ allowSampleMail: event.target.checked })} />Sample mail</label>
              <label className="toggle-row"><input type="checkbox" checked={realDataSettings.requireSourceLabels} onChange={(event) => onPatchRealDataSettings({ requireSourceLabels: event.target.checked })} />Require source labels</label>
            </div>
          )}
          <p className="meta-line">Placeholder/sample data is allowed only as labeled local data. No external actions are enabled by this setting.</p>
        </article>

        <article className="mini-panel settings-section">
          <div className="card-title-row">
            <h3>Role Model Mapping</h3>
            <span className="eyebrow">{modelRoles.length} roles</span>
          </div>
          {modelRoles.map((role) => (
            <div className="role-setting" key={role.id}>
              <strong>{role.roleName.replace(/_/g, " ")}</strong>
              <input value={role.primaryProvider} onChange={(event) => onPatchModelRole(role.id, { primaryProvider: event.target.value })} />
              <input value={role.primaryModel} onChange={(event) => onPatchModelRole(role.id, { primaryModel: event.target.value })} />
              <small>{role.notes}</small>
            </div>
          ))}
        </article>

        <article className="mini-panel">
          <div className="card-title-row">
            <h3>Recent Usage</h3>
            <span className="eyebrow">{usageLedger.length} entries</span>
          </div>
          {usageLedger.slice(0, 6).map((entry) => (
            <div className="compact-record" key={entry.id}>
              <strong>{entry.agentName} / {entry.model}</strong>
              <div className="lead-meta-grid">
                <span>{entry.provider}</span>
                <span>{entry.totalTokenEstimate} est. tokens</span>
                <span>{entry.estimatedCostUsd == null ? "cost unknown" : `$${entry.estimatedCostUsd.toFixed(6)}`}</span>
                <span>{entry.status}</span>
              </div>
            </div>
          ))}
          {pricingConfigs.slice(0, 4).map((config) => (
            <p className="meta-line" key={config.id}>{config.model}: {config.inputPricePerMillionTokens == null ? "pricing not configured" : `$${config.inputPricePerMillionTokens}/M in`} / {config.outputPricePerMillionTokens == null ? "pricing not configured" : `$${config.outputPricePerMillionTokens}/M out`}</p>
          ))}
        </article>
      </div>
    </section>
  );
}
