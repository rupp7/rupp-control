import type { ActivityLogEntry, BusinessLead } from "../types/mission";

const BACKEND_BASE_URL = "http://127.0.0.1:8765";

interface BackendWorkflowRun {
  id: string;
  workflowName: string;
  status: "queued" | "running" | "completed" | "failed";
  createdAt: string;
  updatedAt: string;
  logs: ActivityLogEntry[];
  createdLeadIds: string[];
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const controller = new AbortController();
  const timeout = window.setTimeout(() => controller.abort(), 2500);

  try {
    const response = await fetch(`${BACKEND_BASE_URL}${path}`, {
      ...init,
      signal: controller.signal,
      headers: {
        "Content-Type": "application/json",
        ...init?.headers,
      },
    });

    if (!response.ok) {
      throw new Error(`Backend request failed with ${response.status}`);
    }

    return (await response.json()) as T;
  } finally {
    window.clearTimeout(timeout);
  }
}

export async function checkBackendHealth(): Promise<boolean> {
  const health = await request<{ status: string }>("/health");
  return health.status === "ok";
}

export async function runBackendLocalBusinessScan(): Promise<BackendWorkflowRun> {
  return request<BackendWorkflowRun>("/workflows/local-business-scan", {
    method: "POST",
    body: JSON.stringify({}),
  });
}

export async function fetchBackendLeads(): Promise<BusinessLead[]> {
  return request<BusinessLead[]>("/leads");
}
