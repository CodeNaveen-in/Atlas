const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:5000/api";

export class ApiError extends Error {
  constructor(message: string, readonly status: number) {
    super(message);
    this.name = "ApiError";
  }
}

export type User = { id: number; full_name: string; email: string };
export type Task = { id: number; title: string; description: string; estimated_minutes: number; is_completed: boolean };
export type DayPlan = { id: number; day_number: number; date: string; theme: string; phase_name: string; tasks: Task[] };
export type Project = { id: number; category: string; title: string; description: string; status: string; current_day?: number; progress?: number; completed_tasks?: number; total_tasks?: number; has_roadmap?: boolean };

export async function api<T>(path: string, options: RequestInit = {}): Promise<T> {
  let response: Response;
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 10_000);
  const headers = new Headers(options.headers);
  if (options.body && !headers.has("Content-Type")) headers.set("Content-Type", "application/json");
  try {
    response = await fetch(`${API}${path}`, { ...options, credentials: "include", headers, signal: options.signal ?? controller.signal });
  } catch {
    if (controller.signal.aborted) throw new Error("Atlas did not respond in time. Check that the Flask server is running.");
    throw new Error("Unable to reach Atlas. Check that the Flask server is running and its CORS origin is allowed.");
  } finally {
    clearTimeout(timeout);
  }
  const body = await response.json().catch(() => ({}));
  if (!response.ok || body.success === false) throw new ApiError(body.message ?? (response.status === 401 ? "Please sign in to continue." : "Something went wrong. Please try again."), response.status);
  return body.data as T;
}
