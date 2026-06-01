import { Gauge, KeyRound, Pause, Play, RefreshCw, ShieldCheck, Zap } from "lucide-react";
import { useState } from "react";
import type {
  AlfonzoStatus,
  CostSummary,
  LiveAlfonzoTestResult,
  LiveOperationsSettings,
  LiveOperationsSettingsPatch,
  LiveOperationsStatus,
  LiveRunCostPreview,
  OpenAIKeychainStatus,
  OpenAIProviderStatus,
  OperationsActivitySummary,
  SourceReadinessItem,
} from "../../types/mission";

interface LiveOperationsPanelProps {
  settings?: LiveOperationsSettings;
  status?: LiveOperationsStatus;
  costPreview?: LiveRunCostPreview;
  alfonzoLiveTestResult?: LiveAlfonzoTestResult;
  sourceReadiness: SourceReadinessItem[];
  activitySummary?: OperationsActivitySummary;
  openAIStatus?: OpenAIProviderStatus;
  keychainStatus?: OpenAIKeychainStatus;
  alfonzoStatus?: AlfonzoStatus;
  costSummary?: CostSummary;
  onRefresh: () => void;
  onEnableGuidedLive: () => void;
  onEnableLivePilot: () => void;
  onPreviewLiveRunCost: () => void;
  onRunLowCostLivePilot: () => void;
  onTestAlfonzoLive: () => void;
  onPauseLive: () => void;
  onPatchSettings: (patch: LiveOperationsSettingsPatch) => void;
  onStoreOpenAIKey: (apiKey: string) => void;
  onTestOpenAI: () => void;
}

export function LiveOperationsPanel({
  settings,
  status,
  costPreview,
  alfonzoLiveTestResult,
  sourceReadiness,
  activitySummary,
  openAIStatus,
  keychainStatus,
  alfonzoStatus,
  costSummary,
  onRefresh,
  onEnableGuidedLive,
  onEnableLivePilot,
  onPreviewLiveRunCost,
  onRunLowCostLivePilot,
  onTestAlfonzoLive,
  onPauseLive,
  onPatchSettings,
  onStoreOpenAIKey,
  onTestOpenAI,
}: LiveOperationsPanelProps) {
  const [apiKey, setApiKey] = useState("");

  function submitKey() {
    if (!apiKey.trim()) return;
    onStoreOpenAIKey(apiKey.trim());
    setApiKey("");
  }

  return (
    <section className="panel-card wide-panel">
      <div className="panel-header">
        <div>
          <span className="eyebrow">Live Operations Setup</span>
          <h2>OpenAI Activation + Source Readiness</h2>
        </div>
        <button className="secondary-button" onClick={onRefresh} type="button"><RefreshCw size={15} />Refresh</button>
      </div>

      <div className="status-strip">
        <div><strong>{status?.alfonzoLiveStatus ?? "unknown"}</strong><span>Alfonzo mode</span></div>
        <div><strong>{status?.selectedAlfonzoProvider ?? "unknown"}</strong><span>Provider</span></div>
        <div><strong>{status?.selectedAlfonzoModel ?? "unknown"}</strong><span>Model</span></div>
        <div><strong>${(status?.budgetRemaining ?? 0).toFixed(2)}</strong><span>Daily budget left</span></div>
      </div>

      <div className="mini-panel emphasis-panel">
        <div className="panel-header compact-header">
          <div>
            <span className="eyebrow">Cost-Optimized Live Pilot</span>
            <h3><Gauge size={16} /> Low-cost OpenAI controls</h3>
          </div>
          <strong>{settings?.mode ?? "unknown"}</strong>
        </div>
        <div className="status-strip">
          <div><strong>${(costSummary?.dailyBudgetUsd ?? 0).toFixed(2)}</strong><span>daily budget</span></div>
          <div><strong>${(costSummary?.monthlyBudgetUsd ?? 0).toFixed(2)}</strong><span>monthly budget</span></div>
          <div><strong>{settings?.maxCloudCallsPerRun ?? 0}</strong><span>max cloud/run</span></div>
          <div><strong>{settings?.maxCloudCallsPerCycle ?? 0}</strong><span>max cloud/cycle</span></div>
        </div>
        <div className="detail-grid">
          <span>Cost preview required</span><strong>{settings?.requireCostPreviewBeforeRun ? "yes" : "no"}</strong>
          <span>Compact prompts</span><strong>{settings?.preferCompactPrompts ? "yes" : "no"}</strong>
          <span>Prompt compression</span><strong>{settings?.enablePromptCompression ? "yes" : "no"}</strong>
          <span>Cloud sub-agents</span><strong>{settings?.enableCloudForSubAgents ? "allowlisted" : "off"}</strong>
          <span>Sub-agent allowlist</span><strong>{settings?.cloudSubAgentAllowlist?.join(", ") || "none"}</strong>
        </div>
        <div className="button-row">
          <button className="primary-button" onClick={onEnableLivePilot} type="button"><Zap size={15} />Enable Live Pilot</button>
          <button className="secondary-button" onClick={onPreviewLiveRunCost} type="button">Preview Cost Before Run</button>
          <button className="secondary-button" onClick={onRunLowCostLivePilot} type="button"><Play size={15} />Run Low-Cost Live Pilot</button>
          <button className="secondary-button" onClick={onTestAlfonzoLive} type="button">Test Alfonzo Live</button>
        </div>
        {costPreview ? (
          <div className="result-card">
            <strong>{costPreview.willRun ? "Preview: within configured limits" : "Preview: blocked"}</strong>
            <p>
              Expected {costPreview.projectedCloudCalls} cloud call(s), {costPreview.projectedLocalFallbackCalls} local/fallback call(s),
              approx {costPreview.estimatedInputTokens + costPreview.estimatedOutputTokens} tokens.
              Estimated cost: {typeof costPreview.estimatedCostMaxUsd === "number" ? `$${costPreview.estimatedCostMaxUsd.toFixed(6)}` : "unknown"}.
            </p>
            <div className="tag-list">
              {costPreview.modelsExpected.map((model) => <span key={model}>{model}</span>)}
              {costPreview.blockers.map((item) => <span className="warning-tag" key={item}>{item}</span>)}
              {costPreview.warnings.map((item) => <span className="warning-tag" key={item}>{item}</span>)}
            </div>
          </div>
        ) : null}
        {alfonzoLiveTestResult ? (
          <div className="result-card">
            <strong>Alfonzo live test: {alfonzoLiveTestResult.status}</strong>
            <p>{alfonzoLiveTestResult.message} {alfonzoLiveTestResult.recommendedAction}</p>
            <div className="detail-grid">
              <span>Execution mode</span><strong>{alfonzoLiveTestResult.execution?.executionMode ?? "not run"}</strong>
              <span>Provider/model</span><strong>{alfonzoLiveTestResult.execution ? `${alfonzoLiveTestResult.execution.selectedProvider}/${alfonzoLiveTestResult.execution.selectedModel}` : "none"}</strong>
              <span>Estimated cost</span><strong>{typeof alfonzoLiveTestResult.estimatedCostUsd === "number" ? `$${alfonzoLiveTestResult.estimatedCostUsd.toFixed(6)}` : "n/a"}</strong>
            </div>
          </div>
        ) : null}
      </div>

      <div className="two-column-grid">
        <div className="mini-panel">
          <h3>OpenAI Activation Wizard</h3>
          <div className="detail-grid">
            <span>API key detected</span><strong>{openAIStatus?.apiKeyPresent ? "yes" : "no"}</strong>
            <span>Secure key source</span><strong>{keychainStatus?.source ?? "none"}</strong>
            <span>Provider enabled</span><strong>{openAIStatus?.enabled ? "yes" : "no"}</strong>
            <span>Alfonzo provider</span><strong>{alfonzoStatus?.selectedProvider ?? "unknown"}</strong>
            <span>Cost governance</span><strong>{status?.costGovernanceReady ? "ready" : "needs setup"}</strong>
            <span>Fallback active</span><strong>{alfonzoStatus?.fallbackActive ? "yes" : "no"}</strong>
          </div>
          <p className="meta-line">Environment setup: export OPENAI_API_KEY="..." then restart the backend. On macOS, you can store the key in Keychain below. The key is never stored in SQLite or displayed after saving.</p>
          <div className="inline-form">
            <input
              type="password"
              value={apiKey}
              onChange={(event) => setApiKey(event.target.value)}
              placeholder="Paste OpenAI key for macOS Keychain"
            />
            <button className="secondary-button" onClick={submitKey} type="button"><KeyRound size={15} />Store Key</button>
          </div>
          <div className="button-row">
            <button className="primary-button" onClick={onEnableGuidedLive} type="button"><Play size={15} />Enable Guided Live</button>
            <button className="secondary-button" onClick={onTestOpenAI} type="button">Test OpenAI</button>
            <button className="secondary-button" onClick={onPauseLive} type="button"><Pause size={15} />Pause</button>
          </div>
        </div>

        <div className="mini-panel">
          <h3>Live Setup Checklist</h3>
          <ul className="clean-list">
            <li className={openAIStatus?.apiKeyPresent ? "ok" : "warn"}>OpenAI key configured</li>
            <li className={openAIStatus?.status === "connected" || openAIStatus?.status === "enabled" ? "ok" : "warn"}>OpenAI provider enabled/testable</li>
            <li className={alfonzoStatus?.selectedProvider === "openai-cloud" ? "ok" : "warn"}>Alfonzo mapped to OpenAI</li>
            <li className={costSummary && costSummary.dailyBudgetUsd > 0 ? "ok" : "warn"}>Cost governance active</li>
            <li className={settings?.requireApprovalForExternalActions ? "ok" : "warn"}>External actions approval-gated</li>
            <li className={status?.readyForLiveSafeRun ? "ok" : "warn"}>Ready for live-safe run</li>
          </ul>
          <div className="button-row">
            <label className="toggle-line">
              <input
                type="checkbox"
                checked={settings?.requireOpenAIForAlfonzo ?? false}
                onChange={(event) => onPatchSettings({ requireOpenAIForAlfonzo: event.target.checked })}
              />
              Require OpenAI for Alfonzo
            </label>
            <label className="toggle-line">
              <input
                type="checkbox"
                checked={settings?.allowEmergencyFallback ?? true}
                onChange={(event) => onPatchSettings({ allowEmergencyFallback: event.target.checked })}
              />
              Allow emergency fallback
            </label>
          </div>
        </div>
      </div>

      {(status?.blockers.length || status?.warnings.length) ? (
        <div className="warning-band">
          {[...(status?.blockers ?? []), ...(status?.warnings ?? [])].map((item) => <span key={item}>{item}</span>)}
        </div>
      ) : null}

      <div className="mini-panel">
        <h3>Real Source Readiness</h3>
        <div className="compact-table">
          {sourceReadiness.map((item) => (
            <div className="table-row" key={item.division}>
              <strong>{item.division}</strong>
              <span>{item.liveReadinessScore}% ready</span>
              <span>{item.realRecordsCount} real / {item.placeholderRecordsCount} placeholder</span>
              <span>{item.nextConnectorNeeded}</span>
            </div>
          ))}
        </div>
      </div>

      <div className="mini-panel">
        <h3><ShieldCheck size={16} /> Logs-First Operations Summary</h3>
        <div className="status-strip">
          <div><strong>{activitySummary?.completedCycles ?? 0}</strong><span>completed cycles</span></div>
          <div><strong>{activitySummary?.recentAgentExecutions ?? 0}</strong><span>agent executions</span></div>
          <div><strong>{activitySummary?.pendingApprovals ?? 0}</strong><span>approvals</span></div>
          <div><strong>${(activitySummary?.estimatedCostToday ?? 0).toFixed(4)}</strong><span>today cost</span></div>
        </div>
        <div className="tag-list">
          {(activitySummary?.highlights ?? []).map((item) => <span key={item}>{item}</span>)}
          {(activitySummary?.warnings ?? []).map((item) => <span className="warning-tag" key={item}>{item}</span>)}
        </div>
      </div>
    </section>
  );
}
