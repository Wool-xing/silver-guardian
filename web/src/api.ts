const BASE = "/api";

function token() {
  return localStorage.getItem("access_token") || "";
}

async function request(method: string, path: string, body?: unknown) {
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (token()) headers["Authorization"] = `Bearer ${token()}`;
  const res = await fetch(`${BASE}${path}`, {
    method, headers,
    body: body ? JSON.stringify(body) : undefined,
  });
  if (res.status === 401) { localStorage.removeItem("access_token"); window.dispatchEvent(new CustomEvent("auth:logout")); return; }
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    const msg = typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail);
    throw new Error(msg || "Request failed");
  }
  return res.json();
}

async function list(path: string) {
  const sep = path.includes("?") ? "&" : "?";
  const data = await request("GET", `${path}${sep}page_size=100`);
  return data.items || data;
}

export const auth = {
  register: (data: { phone: string; password: string; full_name: string }) =>
    request("POST", "/auth/register", data).then((r) => {
      localStorage.setItem("access_token", r.access_token);
      return r;
    }),
  login: (data: { phone: string; password: string }) =>
    request("POST", "/auth/login", data).then((r) => {
      localStorage.setItem("access_token", r.access_token);
      return r;
    }),
  logout: () => request("POST", "/auth/logout").finally(() => { localStorage.removeItem("access_token"); window.dispatchEvent(new CustomEvent("auth:logout")); }),
  isLoggedIn: () => !!token(),
};

export const elders = {
  list: () => list("/elders/"),
  create: (data: Record<string, unknown>) => request("POST", "/elders/", data),
  get: (id: string) => request("GET", `/elders/${id}`),
  update: (id: string, data: Record<string, unknown>) => request("PUT", `/elders/${id}`, data),
  delete: (id: string) => request("DELETE", `/elders/${id}`),
};

export const activity = {
  log: (data: { elder_id: string; record_type: string; data: Record<string, unknown> }) =>
    request("POST", "/activity/", data),
  list: (elderId: string, type?: string) =>
    list(`/activity/${elderId}${type ? `?record_type=${type}` : ""}`),
};

export const briefs = {
  list: (elderId: string) => list(`/briefs/${elderId}`),
  generate: (elderId: string) => request("POST", `/briefs/${elderId}`),
};

export const alerts = {
  list: (elderId: string) => list(`/alerts/${elderId}`),
  create: (data: Record<string, unknown>) => request("POST", "/alerts/", data),
  resolve: (id: string) => request("PUT", `/alerts/${id}/resolve`),
  fraudCheck: (data: { elder_id: string; check_type: string; content: string }) =>
    request("POST", "/alerts/fraud-check", data),
};

export const medications = {
  list: (elderId: string) => list(`/medications/${elderId}`),
  create: (data: Record<string, unknown>) => request("POST", "/medications/", data),
  update: (id: string, data: Record<string, unknown>) => request("PUT", `/medications/${id}`, data),
  delete: (id: string) => request("DELETE", `/medications/${id}`),
  logTaken: (medicationId: string) => request("POST", `/medications/${medicationId}/log`),
  logs: (medicationId: string) => list(`/medications/${medicationId}/logs`),
};

export const tasks = {
  list: () => list("/tasks/"),
  create: (data: Record<string, unknown>) => request("POST", "/tasks/", data),
  update: (id: string, data: Record<string, unknown>) => request("PUT", `/tasks/${id}`, data),
  complete: (id: string, summary?: string) =>
    request("POST", `/tasks/${id}/complete?result_summary=${encodeURIComponent(summary || "")}`),
};

export const uploads = {
  upload: async (file: File) => {
    const form = new FormData();
    form.append("file", file);
    const headers: Record<string, string> = {};
    const t = token();
    if (t) headers["Authorization"] = `Bearer ${t}`;
    const res = await fetch(`${BASE}/uploads/`, { method: "POST", headers, body: form });
    if (!res.ok) throw new Error("Upload failed");
    return res.json();
  },
};

export const seed = { create: () => request("POST", "/seed/") };

export const family = {
  list: (elderId: string) => request("GET", `/family/${elderId}`),
  add: (elderId: string, data: { elder_id: string; guardian_phone: string; relationship: string }) =>
    request("POST", `/family/${elderId}`, data),
  remove: (elderId: string, guardianId: string) =>
    request("DELETE", `/family/${elderId}/${guardianId}`),
};
