import type { HealthResponse, JobListResponse, JobStats, SummaryStats } from "./types";

const SESSION_KEY = "removebg_session_id";

function getSessionId(): string {
  let id = localStorage.getItem(SESSION_KEY);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(SESSION_KEY, id);
  }
  return id;
}

async function parseError(res: Response): Promise<never> {
  let detail = res.statusText;
  try {
    const data = await res.json();
    detail = data.detail ?? JSON.stringify(data);
  } catch {
    /* ignore */
  }
  throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
}

export async function fetchHealth(): Promise<HealthResponse> {
  const res = await fetch("/api/health");
  if (!res.ok) await parseError(res);
  return res.json();
}

export async function removeBackground(
  file: File,
  options: {
    keepOriginalSize: boolean;
    background: string;
    inferSize: number;
  }
): Promise<JobStats> {
  const form = new FormData();
  form.append("file", file);
  form.append("keep_original_size", String(options.keepOriginalSize));
  form.append("background", options.background);
  form.append("infer_size", String(options.inferSize));

  const res = await fetch("/api/remove-bg", {
    method: "POST",
    headers: {
      "X-Session-Id": getSessionId(),
    },
    body: form,
  });
  if (!res.ok) await parseError(res);
  return res.json();
}

export async function fetchJobs(params?: {
  limit?: number;
  offset?: number;
  status?: string;
  sort_by?: string;
  sort_dir?: string;
}): Promise<JobListResponse> {
  const q = new URLSearchParams();
  if (params?.limit) q.set("limit", String(params.limit));
  if (params?.offset) q.set("offset", String(params.offset));
  if (params?.status) q.set("status", params.status);
  if (params?.sort_by) q.set("sort_by", params.sort_by);
  if (params?.sort_dir) q.set("sort_dir", params.sort_dir);
  const res = await fetch(`/api/jobs?${q}`);
  if (!res.ok) await parseError(res);
  return res.json();
}

export async function fetchJob(jobId: string): Promise<JobStats> {
  const res = await fetch(`/api/jobs/${jobId}`);
  if (!res.ok) await parseError(res);
  return res.json();
}

export async function fetchSummary(): Promise<SummaryStats> {
  const res = await fetch("/api/stats/summary");
  if (!res.ok) await parseError(res);
  return res.json();
}

export function resultUrl(jobId: string): string {
  return `/api/jobs/${jobId}/result`;
}

export function inputUrl(jobId: string): string {
  return `/api/jobs/${jobId}/input`;
}
