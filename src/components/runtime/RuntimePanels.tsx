import { Cpu, GitBranch, PlayCircle, Router, ShieldCheck } from "lucide-react";
import { useState } from "react";
import type {
  AgentExecutionResult,
  AgentRuntimeProfile,
  Division,
  ModelProvider,
  ModelRouteDecision,
  OllamaHealth,
  OllamaModelInfo,
  RouteFeedbackRating,
} from "../../types/mission";

interface RuntimePanelsProps {
  divisions: Division[];
  profiles: AgentRuntimeProfile[];
  providers: ModelProvider[];
  routeDecisions: ModelRouteDecision[];
  ollamaHealth?: OllamaHealth;
  ollamaModels: OllamaModelInfo[];
  latestExecution?: AgentExecutionResult;
  onRouteFeedback: (decision: ModelRouteDecision, rating: RouteFeedbackRating) => void;
  onRefreshOllama: () => void;
  onTestOllama: () => void;
  onExecuteAgent: (input: { agentName: string; division: string; taskType: string; prompt: string }) => void;
}

export function RuntimePanels({
  divisions,
  profiles,
  providers,
  routeDecisions,
  ollamaHealth,
  ollamaModels,
  latestExecution,
  onRouteFeedback,
  onRefreshOllama,
  onTestOllama,
  onExecuteAgent,
}: RuntimePanelsProps) {
  const [selectedAgentName, setSelectedAgentName] = useState(profiles[0]?.agentName ?? "Alfonzo - Boss Agent");
  const [taskType, setTaskType] = useState("manual_test");
  const [prompt, setPrompt] = useState("Summarize the highest-value next action in one short paragraph.");
  const selectedProfile = profiles.find((profile) => profile.agentName === selectedAgentName) ?? profiles[0];

  return (
    <section className="panel runtime-panel">
      <div className="section-heading runtime-heading">
        <div>
          <span className="eyebrow">Runtime Layer</span>
          <h2>Agent Departments / Model Router</h2>
        </div>
        <ShieldCheck size={18} />
      </div>

      <div className="runtime-grid">
        <section className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Divisions</h3>
            <GitBranch size={15} />
          </div>
          {divisions.map((division) => (
            <article className="compact-record" key={division.id}>
              <strong>{division.name}</strong>
              <p>{division.description}</p>
              <div className="lead-meta-grid">
                <span>Agents: {division.agents.length}</span>
                <span>Status: {division.status.replace("_", " ")}</span>
                <span>Active: {division.activeMissionCount}</span>
                <span>Setup: {division.requiresSetup ? "required" : "ready"}</span>
              </div>
            </article>
          ))}
        </section>

        <section className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Agent Runtime</h3>
            <Cpu size={15} />
          </div>
          {profiles.map((profile) => (
            <article className="compact-record" key={profile.id}>
              <strong>{profile.agentName}</strong>
              <p>{profile.role}</p>
              <div className="lead-meta-grid">
                <span>Division: {profile.division}</span>
                <span>Autonomy: {profile.autonomyLevel.replace("_", " ")}</span>
                <span>Preferred: {profile.preferredModelProvider} / {profile.preferredModel}</span>
                <span>Fallback: {profile.fallbackModelProvider} / {profile.fallbackModel}</span>
                <span>Max risk: {profile.maxRiskAllowedWithoutApproval}</span>
                <span>{profile.enabled ? "Enabled" : "Disabled"}</span>
              </div>
            </article>
          ))}
        </section>

        <section className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Providers</h3>
            <Router size={15} />
          </div>
          {providers.map((provider) => (
            <article className="compact-record" key={provider.id}>
              <strong>{provider.name}</strong>
              <p>{provider.notes}</p>
              <div className="lead-meta-grid">
                <span>Type: {provider.type.replace("_", " ")}</span>
                <span>Status: {provider.status.replace("_", " ")}</span>
                <span>Tools: {provider.supportsToolUse ? "yes" : "no"}</span>
                <span>Code: {provider.supportsCodeExecution ? "yes" : "no"}</span>
              </div>
            </article>
          ))}
          <article className="compact-record">
            <strong>Ollama runtime</strong>
            <p>{ollamaHealth?.detail ?? "No Ollama health check yet."}</p>
            <div className="lead-meta-grid">
              <span>Status: {ollamaHealth?.status.replace("_", " ") ?? "unknown"}</span>
              <span>Models: {ollamaModels.length}</span>
            </div>
            <div className="feedback-row">
              <button onClick={onRefreshOllama} type="button">Refresh Ollama</button>
              <button onClick={onTestOllama} type="button">Test Ollama</button>
            </div>
            {ollamaModels.slice(0, 5).map((model) => (
              <p key={model.name}>{model.name}</p>
            ))}
          </article>
        </section>

        <section className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Recent Routes</h3>
            <span className="eyebrow">{routeDecisions.length} decisions</span>
          </div>
          {routeDecisions.slice(0, 8).map((decision) => (
            <article className="compact-record" key={decision.id}>
              <strong>{decision.agentName}</strong>
              <p>{decision.taskType}: {decision.selectedProvider} / {decision.selectedModel}</p>
              <p>{decision.reason}</p>
              <div className="lead-meta-grid">
                <span>Mode: {decision.executionMode.replace(/_/g, " ")}</span>
                <span>Fallback: {decision.fallbackUsed ? "yes" : "no"}</span>
                <span>Cost: {decision.estimatedCostLevel}</span>
                <span>Risk: {decision.riskLevel}</span>
                <span>Timeout: {decision.timeoutSeconds ? `${decision.timeoutSeconds}s` : "n/a"}</span>
                <span>Health: {decision.providerHealthAtDecision ?? "unknown"}</span>
              </div>
              {decision.settingInfluence && <p>{decision.settingInfluence}</p>}
              {decision.warning && <p>{decision.warning}</p>}
              <div className="feedback-row">
                {[
                  ["good_route", "Good"],
                  ["bad_route", "Bad"],
                  ["too_expensive", "Expensive"],
                  ["too_weak", "Weak"],
                  ["too_slow", "Slow"],
                  ["failed", "Failed"],
                ].map(([value, label]) => (
                  <button key={value} onClick={() => onRouteFeedback(decision, value as RouteFeedbackRating)} type="button">{label}</button>
                ))}
              </div>
            </article>
          ))}
          {routeDecisions.length === 0 && <p className="meta-line">No model route decisions yet.</p>}
        </section>

        <section className="mini-panel runtime-section">
          <div className="card-title-row">
            <h3>Test Agent Execution</h3>
            <PlayCircle size={15} />
          </div>
          <div className="mission-form">
            <label>
              Agent
              <select value={selectedAgentName} onChange={(event) => setSelectedAgentName(event.target.value)}>
                {profiles.map((profile) => (
                  <option key={profile.id} value={profile.agentName}>{profile.agentName}</option>
                ))}
              </select>
            </label>
            <label>
              Task type
              <input value={taskType} onChange={(event) => setTaskType(event.target.value)} />
            </label>
            <label>
              Prompt
              <textarea value={prompt} onChange={(event) => setPrompt(event.target.value)} rows={4} />
            </label>
            <button
              className="primary-button"
              onClick={() => {
                if (!selectedProfile || !prompt.trim()) return;
                onExecuteAgent({
                  agentName: selectedProfile.agentName,
                  division: selectedProfile.division,
                  taskType,
                  prompt,
                });
              }}
              type="button"
            >
              Run Execution
            </button>
          </div>
          {latestExecution ? (
            <article className="compact-record">
              <strong>{latestExecution.agentName}</strong>
              <p>{latestExecution.taskType}</p>
              <p>{String(latestExecution.output["preview"] ?? latestExecution.output["text"] ?? "No output.")}</p>
              <div className="lead-meta-grid">
                <span>Mode: {latestExecution.executionMode.replace(/_/g, " ")}</span>
                <span>Provider: {latestExecution.selectedProvider}</span>
                <span>Model: {latestExecution.selectedModel}</span>
                <span>Fallback: {latestExecution.fallbackUsed ? "yes" : "no"}</span>
                <span>Status: {latestExecution.status.replace(/_/g, " ")}</span>
                <span>Duration: {latestExecution.durationMs ? `${latestExecution.durationMs}ms` : "n/a"}</span>
                <span>Timeout: {latestExecution.timeoutSeconds ? `${latestExecution.timeoutSeconds}s` : "n/a"}</span>
              </div>
              <p>{latestExecution.routeReason}</p>
              {latestExecution.settingInfluence && <p>{latestExecution.settingInfluence}</p>}
              {latestExecution.fallbackReason && <p>{latestExecution.fallbackReason}</p>}
              {latestExecution.error && <p>{latestExecution.error}</p>}
            </article>
          ) : (
            <p className="meta-line">No agent execution recorded yet.</p>
          )}
        </section>
      </div>
    </section>
  );
}
