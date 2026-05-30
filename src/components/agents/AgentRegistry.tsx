import type { Agent } from "../../types/mission";
import { AgentCard } from "./AgentCard";

interface AgentRegistryProps {
  agents: Agent[];
}

export function AgentRegistry({ agents }: AgentRegistryProps) {
  return (
    <section className="panel registry-panel">
      <div className="section-heading">
        <span className="eyebrow">Registry</span>
        <h2>Agent Network</h2>
      </div>
      <div className="agent-list">
        {agents.map((agent) => (
          <AgentCard key={agent.id} agent={agent} />
        ))}
      </div>
    </section>
  );
}
