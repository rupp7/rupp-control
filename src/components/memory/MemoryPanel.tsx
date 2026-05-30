import { Brain, Plus } from "lucide-react";
import { useState } from "react";
import type { MemoryNote } from "../../types/mission";
import { formatDateTime } from "../../utils/time";

interface MemoryPanelProps {
  notes: MemoryNote[];
  onAddNote: (content: string) => void;
}

export function MemoryPanel({ notes, onAddNote }: MemoryPanelProps) {
  const [content, setContent] = useState("");

  function submitNote(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!content.trim()) return;
    onAddNote(content.trim());
    setContent("");
  }

  return (
    <section className="panel memory-panel">
      <div className="section-heading">
        <span className="eyebrow">Doctrine</span>
        <h2>Memory / Decisions</h2>
      </div>
      <form className="memory-form" onSubmit={submitNote}>
        <Brain size={17} />
        <input
          value={content}
          onChange={(event) => setContent(event.target.value)}
          placeholder="Add a decision, constraint, or preference"
        />
        <button aria-label="Add memory note" type="submit">
          <Plus size={17} />
        </button>
      </form>
      <div className="memory-list">
        {notes.map((note) => (
          <article className="memory-note" key={note.id}>
            <span>{formatDateTime(note.timestamp)}</span>
            <p>{note.content}</p>
          </article>
        ))}
      </div>
    </section>
  );
}
