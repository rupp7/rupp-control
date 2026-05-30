import { Cpu, GitBranch, Router, ShieldCheck } from "lucide-react";
import type { AgentRuntimeProfile, Division, ModelProvider, ModelRouteDecision, RouteFeedbackRating } from "../../types/mission";

interface RuntimePanelsProps {
  divisions: Division[];
  profiles: AgentRuntimeProfile[];
  providers: ModelProvider[];
  routeDecisions: ModelRouteDecision[];
  onRouteFeedback: (decision: ModelRouteDecision, rating: RouteFeedbackRating) => void;
}

export function RuntimePanels({ divisions, profiles, providers, routeDecisions, onRouteFeedback }: RuntimePanelsProps) {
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
                <span>Fallback: {decision.fallbackUsed ? "yes" : "no"}</span>
                <span>Cost: {decision.estimatedCostLevel}</span>
                <span>Risk: {decision.riskLevel}</span>
              </div>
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
      </div>
    </section>
  );
}
