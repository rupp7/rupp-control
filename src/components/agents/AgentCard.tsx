import { Bot, Cpu } from "lucide-react";
import type { Agent } from "../../types/mission";
import { formatDateTime } from "../../utils/time";

interface AgentCardProps {
  agent: Agent;
}

export function AgentCard({ agent }: AgentCardProps) {
  return (
    <article className={`panel-card agent-card status-${agent.status.replace(" ", "-")}`}>
      <div className="card-title-row">
        <div className="agent-title">
          <Bot size={18} />
          <h3>{agent.name}</h3>
        </div>
        <span className="status-pill">{agent.status}</span>
      </div>
      <p className="muted">{agent.role}</p>
      <div className="mission-line">
        <Cpu size={15} />
        <span>{agent.currentMission ?? "No active mission assigned."}</span>
      </div>
      <div className="meta-line">Last activity {formatDateTime(agent.lastActivity)}</div>
      <div className="tag-row">
        {agent.capabilityTags.map((tag) => (
          <span key={tag}>{tag}</span>
        ))}
      </div>
    </article>
  );
}
