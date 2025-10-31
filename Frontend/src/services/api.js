import { API_BASE, TOKEN_KEY } from "./config";

async function jfetch(url, options = {}) {
  const token = localStorage.getItem(TOKEN_KEY);
  const headers = { "Content-Type": "application/json", ...(options.headers||{}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(url, { ...options, headers });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  return res.json();
}

export const Auth = {
  login: (username, password) =>
    jfetch(`${API_BASE}/auth/login`, { method:"POST", body: JSON.stringify({ username, password }) }),
  register: (username, password, display_name=null) =>
    jfetch(`${API_BASE}/auth/register`, { method:"POST", body: JSON.stringify({ username, password, display_name }) }),
};

export const AI = {
  list: () => jfetch(`${API_BASE}/ai/`),
};

export const Match = {
  create: ({ ai_name, ai_level, size = 15, first = "user" }) =>
    jfetch(`${API_BASE}/matches/`, { method:"POST", body: JSON.stringify({ ai_name, ai_level, size, first }) }),
  getBoard: (matchId) => jfetch(`${API_BASE}/board/${matchId}`),
  userMove: (matchId, { r, c }) =>
    jfetch(`${API_BASE}/board/${matchId}/move/user`, { method:"POST", body: JSON.stringify({ r, c, stone:"X" }) }),
};
