import { useState } from "react";
import type { Agent, MissionCategory, MissionPriority } from "../../types/mission";

interface MissionCreatorProps {
  agents: Agent[];
  onCreateMission: (input: {
    title: string;
    description: string;
    priority: MissionPriority;
    assignedAgentId: string;
    category: MissionCategory;
    requiresApproval: boolean;
  }) => void;
}

const priorities: MissionPriority[] = ["low", "medium", "high", "critical"];
const categories: MissionCategory[] = [
  "research",
  "coding",
  "ecommerce",
  "finance",
  "news",
  "automation",
  "local_business",
  "planning",
  "other",
];

export function MissionCreator({ agents, onCreateMission }: MissionCreatorProps) {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState<MissionPriority>("medium");
  const [assignedAgentId, setAssignedAgentId] = useState(agents[0]?.id ?? "operator");
  const [category, setCategory] = useState<MissionCategory>("planning");
  const [requiresApproval, setRequiresApproval] = useState(true);

  function submitMission(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!title.trim() || !description.trim()) return;

    onCreateMission({
      title: title.trim(),
      description: description.trim(),
      priority,
      assignedAgentId,
      category,
      requiresApproval,
    });
    setTitle("");
    setDescription("");
    setPriority("medium");
    setCategory("planning");
    setRequiresApproval(true);
  }

  return (
    <section className="panel creator-panel">
      <div className="section-heading">
        <span className="eyebrow">Manual Tasking</span>
        <h2>Create Mission</h2>
      </div>
      <form className="mission-form" onSubmit={submitMission}>
        <label>
          Mission title
          <input value={title} onChange={(event) => setTitle(event.target.value)} placeholder="Define the target" />
        </label>
        <label>
          Mission description
          <textarea
            value={description}
            onChange={(event) => setDescription(event.target.value)}
            placeholder="Expected output, constraints, and stop conditions"
            rows={4}
          />
        </label>
        <div className="form-grid">
          <label>
            Priority
            <select value={priority} onChange={(event) => setPriority(event.target.value as MissionPriority)}>
              {priorities.map((option) => (
                <option key={option} value={option}>
                  {option}
                </option>
              ))}
            </select>
          </label>
          <label>
            Assigned agent
            <select value={assignedAgentId} onChange={(event) => setAssignedAgentId(event.target.value)}>
              {agents.map((agent) => (
                <option key={agent.id} value={agent.id}>
                  {agent.name}
                </option>
              ))}
            </select>
          </label>
          <label>
            Category
            <select value={category} onChange={(event) => setCategory(event.target.value as MissionCategory)}>
              {categories.map((option) => (
                <option key={option} value={option}>
                  {option}
                </option>
              ))}
            </select>
          </label>
          <label className="toggle-row">
            <input
              checked={requiresApproval}
              onChange={(event) => setRequiresApproval(event.target.checked)}
              type="checkbox"
            />
            Requires approval
          </label>
        </div>
        <button className="primary-button" type="submit">
          Add Mission
        </button>
      </form>
    </section>
  );
}
