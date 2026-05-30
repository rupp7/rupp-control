import { BookOpenCheck } from "lucide-react";

const doctrineFiles = [
  {
    path: "AGENTS.md",
    purpose: "Repo rules for Codex and future coding agents.",
  },
  {
    path: "docs/BOSS_AGENT.md",
    purpose: "Alfonzo identity, schema, and response examples.",
  },
  {
    path: "docs/AUTONOMY_GUARDRAILS.md",
    purpose: "Risk levels, approvals, and autonomous action boundaries.",
  },
  {
    path: "docs/ARCHITECTURE.md",
    purpose: "System architecture and mission flow.",
  },
  {
    path: "docs/ROADMAP.md",
    purpose: "Phased build plan for real agent architecture.",
  },
];

export function DoctrinePanel() {
  return (
    <section className="panel doctrine-panel">
      <div className="section-heading">
        <span className="eyebrow">Operating Doctrine</span>
        <h2>Documentation</h2>
      </div>
      <div className="doctrine-list">
        {doctrineFiles.map((file) => (
          <article className="doctrine-item" key={file.path}>
            <div>
              <BookOpenCheck size={15} />
              <strong>{file.path}</strong>
            </div>
            <p>{file.purpose}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
