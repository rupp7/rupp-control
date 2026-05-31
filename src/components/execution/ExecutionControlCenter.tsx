import { Gauge, RotateCcw, Settings2, Timer, Zap } from "lucide-react";
import { useMemo, useState } from "react";
import type {
  ExecutionModeSetting,
  ExecutionOptimizationRecommendation,
  ExecutionSettings,
  ExecutionSettingsPatch,
  ExecutionStatus,
  OllamaBenchmarkResult,
  OllamaModelInfo,
} from "../../types/mission";

interface ExecutionControlCenterProps {
  settings?: ExecutionSettings;
  status?: ExecutionStatus;
  ollamaModels: OllamaModelInfo[];
  recommendations: ExecutionOptimizationRecommendation[];
  benchmarkResults: OllamaBenchmarkResult[];
  onPatchSettings: (patch: ExecutionSettingsPatch) => void;
  onResetDefaults: () => void;
  onOptimizeForMachine: () => void;
  onGenerateRecommendations: () => void;
  onBenchmarkModel: (model: string) => void;
  onBenchmarkAll: () => void;
}

const modeOptions: ExecutionModeSetting[] = [
  "economy",
  "balanced",
  "high_intelligence",
  "local_only",
  "fallback_only",
  "custom",
];

const modeDescriptions: Record<ExecutionModeSetting, string> = {
  economy: "Fast, low-load mode. Alfonzo/Critic may use models; high-volume agents stay deterministic.",
  balanced: "Default 16GB MacBook mode. Selective real-model use with deterministic operational steps.",
  high_intelligence: "More real-model usage. Higher quality, slower, lower concurrency recommended.",
  local_only: "Only Ollama/local providers plus fallback. No cloud routing.",
  fallback_only: "No model calls. Fast deterministic workflow testing.",
  custom: "Respect individual provider/model/toggle settings.",
};

export function ExecutionControlCenter({
  settings,
  status,
  ollamaModels,
  recommendations,
  benchmarkResults,
  onPatchSettings,
  onResetDefaults,
  onOptimizeForMachine,
  onGenerateRecommendations,
  onBenchmarkModel,
  onBenchmarkAll,
}: ExecutionControlCenterProps) {
  const [selectedBenchmarkModel, setSelectedBenchmarkModel] = useState("");
  const selectedModel = selectedBenchmarkModel || ollamaModels[0]?.name || "";
  const modelNames = useMemo(() => ollamaModels.map((model) => model.name), [ollamaModels]);

  return (
    <section className="panel execution-panel">
      <div className="section-heading runtime-heading">
        <div>
          <span className="eyebrow">Execution Intelligence</span>
          <h2>Execution Control Center</h2>
        </div>
        <Gauge size={18} />
      </div>

      <div className="execution-grid">
        <section className="mini-panel execution-overview">
          <div className="card-title-row">
            <h3>Runtime Status</h3>
            <Zap size={15} />
          </div>
          <p>{status?.healthSummary ?? "Backend execution status has not been loaded."}</p>
          <div className="lead-meta-grid">
            <span>Mode: {status?.currentMode.replace(/_/g, " ") ?? settings?.mode.replace(/_/g, " ") ?? "unknown"}</span>
            <span>Ollama: {status?.ollamaConnected ? "connected" : "disconnected"}</span>
            <span>Active: {status?.activeExecutions ?? 0}</span>
            <span>Real recent: {status?.recentRealModelCount ?? 0}</span>
            <span>Fallback recent: {status?.recentFallbackCount ?? 0}</span>
            <span>Timeouts: {status?.recentTimeoutCount ?? 0}</span>
            <span>Failures: {status?.recentFailureCount ?? 0}</span>
            <span>Avg duration: {status?.averageExecutionDurationMs ? `${status.averageExecutionDurationMs}ms` : "n/a"}</span>
          </div>
          {status?.warnings.map((warning) => <p className="warning-line" key={warning}>{warning}</p>)}
          {status?.recommendedChanges.map((change) => <p className="meta-line" key={change}>{change}</p>)}
        </section>

        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Execution Mode</h3>
            <Settings2 size={15} />
          </div>
          <label className="settings-row">
            Mode
            <select
              value={settings?.mode ?? "balanced"}
              onChange={(event) => onPatchSettings({ mode: event.target.value as ExecutionModeSetting })}
            >
              {modeOptions.map((mode) => (
                <option key={mode} value={mode}>{mode.replace(/_/g, " ")}</option>
              ))}
            </select>
          </label>
          <p>{modeDescriptions[settings?.mode ?? "balanced"]}</p>
          <div className="feedback-row">
            <button onClick={onResetDefaults} type="button"><RotateCcw size={13} />Reset Defaults</button>
            <button onClick={onOptimizeForMachine} type="button"><Timer size={13} />Optimize 16GB Mac</button>
            <button onClick={onGenerateRecommendations} type="button">Recommend Settings</button>
          </div>
        </section>

        <section className="mini-panel settings-section">
          <div className="card-title-row">
            <h3>Role Providers</h3>
            <span className="eyebrow">provider / model</span>
          </div>
          {settings && (
            <div className="settings-grid">
              <RoleSetting label="Alfonzo" provider={settings.alfonzoProvider} model={settings.alfonzoModel} providerKey="alfonzoProvider" modelKey="alfonzoModel" onPatchSettings={onPatchSettings} />
              <RoleSetting label="Critic" provider={settings.criticProvider} model={settings.criticModel} providerKey="criticProvider" modelKey="criticModel" onPatchSettings={onPatchSettings} />
              <RoleSetting label="Research" provider={settings.researchProvider} model={settings.researchModel} providerKey="researchProvider" modelKey="researchModel" onPatchSettings={onPatchSettings} />
              <RoleSetting label="Drafting" provider={settings.draftingProvider} model={settings.draftingModel} providerKey="draftingProvider" modelKey="draftingModel" onPatchSettings={onPatchSettings} />
              <RoleSetting label="Operational" provider={settings.operationalProvider} model={settings.operationalModel} providerKey="operationalProvider" modelKey="operationalModel" onPatchSettings={onPatchSettings} />
              <RoleSetting label="Coding" provider={settings.codingProvider} model={settings.codingModel} providerKey="codingProvider" modelKey="codingModel" onPatchSettings={onPatchSettings} />
            </div>
          )}
        </section>

        <section className="mini-panel settings-section">
          <div className="card-title-row">
            <h3>Role Toggles / Timeouts</h3>
            <span className="eyebrow">guarded</span>
          </div>
          {settings && (
            <div className="settings-grid">
              <ToggleSetting label="Alfonzo model" checked={settings.enableRealModelForAlfonzo} patchKey="enableRealModelForAlfonzo" onPatchSettings={onPatchSettings} />
              <ToggleSetting label="Critic model" checked={settings.enableRealModelForCritic} patchKey="enableRealModelForCritic" onPatchSettings={onPatchSettings} />
              <ToggleSetting label="Research model" checked={settings.enableRealModelForResearchAgents} patchKey="enableRealModelForResearchAgents" onPatchSettings={onPatchSettings} />
              <ToggleSetting label="Drafting model" checked={settings.enableRealModelForDraftingAgents} patchKey="enableRealModelForDraftingAgents" onPatchSettings={onPatchSettings} />
              <ToggleSetting label="Operational model" checked={settings.enableRealModelForOperationalAgents} patchKey="enableRealModelForOperationalAgents" onPatchSettings={onPatchSettings} />
              <ToggleSetting label="Fallback timeout" checked={settings.enableFallbackOnTimeout} patchKey="enableFallbackOnTimeout" onPatchSettings={onPatchSettings} />
              <NumberSetting label="Alfonzo timeout" value={settings.alfonzoTimeoutSeconds} patchKey="alfonzoTimeoutSeconds" onPatchSettings={onPatchSettings} />
              <NumberSetting label="Critic timeout" value={settings.criticTimeoutSeconds} patchKey="criticTimeoutSeconds" onPatchSettings={onPatchSettings} />
              <NumberSetting label="Research timeout" value={settings.researchTimeoutSeconds} patchKey="researchTimeoutSeconds" onPatchSettings={onPatchSettings} />
              <NumberSetting label="Draft timeout" value={settings.draftingTimeoutSeconds} patchKey="draftingTimeoutSeconds" onPatchSettings={onPatchSettings} />
              <NumberSetting label="Operational timeout" value={settings.operationalTimeoutSeconds} patchKey="operationalTimeoutSeconds" onPatchSettings={onPatchSettings} />
              <NumberSetting label="Max concurrent" value={settings.maxConcurrentExecutions} patchKey="maxConcurrentExecutions" onPatchSettings={onPatchSettings} />
            </div>
          )}
        </section>

        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Local Models</h3>
            <span className="eyebrow">{modelNames.length} detected</span>
          </div>
          <label className="settings-row">
            Benchmark model
            <select value={selectedModel} onChange={(event) => setSelectedBenchmarkModel(event.target.value)}>
              {modelNames.length === 0 && <option value="">No local models</option>}
              {modelNames.map((model) => <option key={model} value={model}>{model}</option>)}
            </select>
          </label>
          <div className="feedback-row">
            <button disabled={!selectedModel} onClick={() => onBenchmarkModel(selectedModel)} type="button">Benchmark Selected Model</button>
            <button disabled={modelNames.length === 0} onClick={onBenchmarkAll} type="button">Benchmark All Local Models</button>
          </div>
          {ollamaModels.slice(0, 6).map((model) => (
            <article className="compact-record" key={model.name}>
              <strong>{model.name}</strong>
              <div className="lead-meta-grid">
                <span>Size: {model.sizeCategory ?? "unknown"}</span>
                <span>Speed: {model.estimatedSpeed ?? "unknown"}</span>
                <span>Fit: {model.localHardwareFit ?? "unknown"}</span>
                <span>Bench: {model.lastBenchmarkDurationMs ? `${model.lastBenchmarkDurationMs}ms` : "not run"}</span>
              </div>
            </article>
          ))}
        </section>

        <section className="mini-panel">
          <div className="card-title-row">
            <h3>Benchmarks / Recommendations</h3>
            <span className="eyebrow">{benchmarkResults.length} results</span>
          </div>
          {benchmarkResults.slice(0, 4).map((result) => (
            <article className="compact-record" key={`${result.model}-${result.createdAt}`}>
              <strong>{result.model} / {result.success ? "success" : "failed"}</strong>
              <p>{result.recommendation}</p>
              <div className="lead-meta-grid">
                <span>Duration: {result.durationMs ? `${result.durationMs}ms` : "n/a"}</span>
                <span>Chars: {result.outputCharacters}</span>
                <span>Error: {result.errorCategory ?? "none"}</span>
                <span>{result.createdAt}</span>
              </div>
              {result.outputPreview && <p>{result.outputPreview}</p>}
              {result.error && <p>{result.error}</p>}
            </article>
          ))}
          {recommendations.slice(0, 5).map((recommendation) => (
            <article className="compact-record" key={recommendation.id}>
              <strong>{recommendation.title}</strong>
              <p>{recommendation.recommendation}</p>
              <p>{recommendation.reason}</p>
              <div className="lead-meta-grid">
                <span>Priority: {recommendation.priority}</span>
                <span>Impact: {recommendation.expectedImpact}</span>
              </div>
            </article>
          ))}
          {benchmarkResults.length === 0 && recommendations.length === 0 && (
            <p className="meta-line">No benchmarks or optimization recommendations yet.</p>
          )}
        </section>
      </div>
    </section>
  );
}

function RoleSetting({
  label,
  provider,
  model,
  providerKey,
  modelKey,
  onPatchSettings,
}: {
  label: string;
  provider: string;
  model: string;
  providerKey: keyof ExecutionSettingsPatch;
  modelKey: keyof ExecutionSettingsPatch;
  onPatchSettings: (patch: ExecutionSettingsPatch) => void;
}) {
  return (
    <div className="role-setting">
      <strong>{label}</strong>
      <input value={provider} onChange={(event) => onPatchSettings({ [providerKey]: event.target.value })} />
      <input value={model} onChange={(event) => onPatchSettings({ [modelKey]: event.target.value })} />
    </div>
  );
}

function ToggleSetting({
  label,
  checked,
  patchKey,
  onPatchSettings,
}: {
  label: string;
  checked: boolean;
  patchKey: keyof ExecutionSettingsPatch;
  onPatchSettings: (patch: ExecutionSettingsPatch) => void;
}) {
  return (
    <label className="toggle-setting">
      <input type="checkbox" checked={checked} onChange={(event) => onPatchSettings({ [patchKey]: event.target.checked })} />
      {label}
    </label>
  );
}

function NumberSetting({
  label,
  value,
  patchKey,
  onPatchSettings,
}: {
  label: string;
  value: number;
  patchKey: keyof ExecutionSettingsPatch;
  onPatchSettings: (patch: ExecutionSettingsPatch) => void;
}) {
  return (
    <label className="settings-row">
      {label}
      <input
        min={1}
        type="number"
        value={value}
        onChange={(event) => onPatchSettings({ [patchKey]: Number(event.target.value) })}
      />
    </label>
  );
}
