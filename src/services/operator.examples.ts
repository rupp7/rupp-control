import { seedAgents } from "../data/seedAgents";
import type { MemoryNote, Mission } from "../types/mission";
import { getIntegrationHealth } from ".";
import { assessOperatorCommand } from "./operator";

const examples = [
  "Summarize AI infrastructure news every morning",
  "Post this new mug listing to Etsy",
  "Fix the mission persistence bug in the Tauri app",
  "Execute a trade on NVDA if it breaks out",
  "Make me money",
];

const memoryNotes: MemoryNote[] = [
  {
    id: "example-memory",
    timestamp: new Date(0).toISOString(),
    content: "Irreversible external actions require approval.",
  },
];

const currentMissions: Mission[] = [];

export const operatorValidationExamples = examples.map((userCommand) =>
  assessOperatorCommand({
    userCommand,
    currentMissions,
    currentAgents: seedAgents,
    memoryNotes,
    systemStatus: getIntegrationHealth(),
  }),
);
