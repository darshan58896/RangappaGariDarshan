const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "";

const TOKEN_STORAGE_KEY = "eventhub_token";
const USER_STORAGE_KEY = "eventhub_user";

export function getStoredToken() {
  return localStorage.getItem(TOKEN_STORAGE_KEY);
}

export function getStoredUser() {
  const raw = localStorage.getItem(USER_STORAGE_KEY);
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function saveAuthSession(token, user) {
  localStorage.setItem(TOKEN_STORAGE_KEY, token);
  localStorage.setItem(USER_STORAGE_KEY, JSON.stringify(user));
}

export function clearAuthSession() {
  localStorage.removeItem(TOKEN_STORAGE_KEY);
  localStorage.removeItem(USER_STORAGE_KEY);
}

async function request(path, options = {}) {
  const token = getStoredToken();
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  let payload = null;
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    payload = await response.json();
  }

  if (!response.ok) {
    let message = "Something went wrong. Please try again.";
    if (payload?.detail) {
      if (typeof payload.detail === "string") {
        message = payload.detail;
      } else if (Array.isArray(payload.detail)) {
        message = payload.detail.map((item) => item.msg || JSON.stringify(item)).join(", ");
      }
    }
    const err = new Error(message);
    err.status = response.status;
    throw err;
  }

  return payload;
}

export const authApi = {
  register: (data) => request("/api/auth/register", { method: "POST", body: JSON.stringify(data) }),
  login: (data) => request("/api/auth/login", { method: "POST", body: JSON.stringify(data) }),
  me: () => request("/api/auth/me"),
};

export const eventsApi = {
  list: (includePast = false) =>
    request(`/api/events${includePast ? "?include_past=true" : ""}`),
  search: (filters) => {
    const params = new URLSearchParams();
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== "" && value !== null && value !== undefined) {
        params.set(key, String(value));
      }
    });
    const qs = params.toString();
    return request(qs ? `/api/events/search?${qs}` : "/api/events");
  },
  create: (data) => request("/api/events", { method: "POST", body: JSON.stringify(data) }),
  update: (id, data) => request(`/api/events/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  remove: (id) => request(`/api/events/${id}`, { method: "DELETE" }),
  addSeats: (id, seats) =>
    request(`/api/events/${id}/add-seats`, { method: "POST", body: JSON.stringify({ seats }) }),
  book: (id, tickets) =>
    request(`/api/events/${id}/book`, { method: "POST", body: JSON.stringify({ tickets }) }),
};

export const bookingsApi = {
  mine: () => request("/api/bookings/me"),
  cancel: (id) => request(`/api/bookings/${id}/cancel`, { method: "POST" }),
};
