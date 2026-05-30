import type { ActivityLogEntry, BusinessLead, MemoryNote, Mission, OperatorAssessment } from "../types/mission";

const STORAGE_KEYS = {
  missions: "mission-control.missions",
  activityLog: "mission-control.activityLog",
  memoryNotes: "mission-control.memoryNotes",
  operatorAssessments: "mission-control.operatorAssessments",
  businessLeads: "mission-control.businessLeads",
} as const;

function readJson<T>(key: string, fallback: T): T {
  try {
    const rawValue = window.localStorage.getItem(key);
    if (!rawValue) return fallback;
    return JSON.parse(rawValue) as T;
  } catch {
    return fallback;
  }
}

function writeJson<T>(key: string, value: T): void {
  window.localStorage.setItem(key, JSON.stringify(value));
}

export function loadMissions(): Mission[] {
  return readJson<Mission[]>(STORAGE_KEYS.missions, []);
}

export function saveMissions(missions: Mission[]): void {
  writeJson(STORAGE_KEYS.missions, missions);
}

export function loadActivityLog(fallback: ActivityLogEntry[]): ActivityLogEntry[] {
  return readJson<ActivityLogEntry[]>(STORAGE_KEYS.activityLog, fallback);
}

export function saveActivityLog(entries: ActivityLogEntry[]): void {
  writeJson(STORAGE_KEYS.activityLog, entries);
}

export function loadMemoryNotes(fallback: MemoryNote[]): MemoryNote[] {
  return readJson<MemoryNote[]>(STORAGE_KEYS.memoryNotes, fallback);
}

export function saveMemoryNotes(notes: MemoryNote[]): void {
  writeJson(STORAGE_KEYS.memoryNotes, notes);
}

export function loadOperatorAssessments(): OperatorAssessment[] {
  return readJson<OperatorAssessment[]>(STORAGE_KEYS.operatorAssessments, []);
}

export function saveOperatorAssessments(assessments: OperatorAssessment[]): void {
  writeJson(STORAGE_KEYS.operatorAssessments, assessments);
}

export function loadBusinessLeads(): BusinessLead[] {
  return readJson<BusinessLead[]>(STORAGE_KEYS.businessLeads, []);
}

export function saveBusinessLeads(leads: BusinessLead[]): void {
  writeJson(STORAGE_KEYS.businessLeads, leads);
}

export function clearMissionControlStorage(): void {
  Object.values(STORAGE_KEYS).forEach((key) => window.localStorage.removeItem(key));
}
