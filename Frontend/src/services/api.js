import { API_BASE, TOKEN_KEY } from "./config";

// --- HEADER HỖ TRỢ ---
const authHeader = () => ({
  "Content-Type": "application/json",
  Authorization: `Bearer ${localStorage.getItem(TOKEN_KEY) || ""}`,
});

const handleResponse = async (r) => {
  if (!r.ok) {
    let err;
    try {
      err = await r.json(); // Thử parse lỗi JSON (ví dụ: { "detail": "..." })
    } catch {
      err = await r.text(); // Nếu không phải JSON, lấy text
    }
    // Ưu tiên hiển thị lỗi "detail" nếu có
    throw new Error(err?.detail || err || "Request failed");
  }
  return r.json();
};

export const Auth = {
  async login(username, password) {
    const r = await fetch(`${API_BASE}/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    const data = await handleResponse(r); // data = { access_token: "..." }
    if (data.access_token) {
      localStorage.setItem(TOKEN_KEY, data.access_token);
    }
    return data;
  },

  async register(username, password) {
    const r = await fetch(`${API_BASE}/auth/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    return handleResponse(r);
  },

  logout() {
    localStorage.removeItem(TOKEN_KEY);
  },

  async getMe() {
    const r = await fetch(`${API_BASE}/auth/users/me`, {
      headers: authHeader(),
    });
    return handleResponse(r);
  }
};


// --- MODULE CŨ ĐÃ CÓ ---
export const Match = {
  // GET board như cũ
  async getBoard(id) {
    const r = await fetch(`${API_BASE}/board/${id}`, { headers: authHeader() });
    return handleResponse(r);
  },

  // Gửi nguyên board_state (Kiến trúc MỚI - Pure State)
  async userMove(id, payload /* { board: string[][], seq: number } */) {
    const r = await fetch(`${API_BASE}/board/${id}/move/user`, {
      method: "POST",
      headers: authHeader(),
      body: JSON.stringify(payload),
    });
    return handleResponse(r); // UI vẫn chỉ tin WS
  },
  
  // SỬA LỖI: Dùng endpoint và payload từ file mẫu của bạn
  async create({ ai_name, ai_level, size = 15, first = "user" }) {
    const r = await fetch(`${API_BASE}/matches/`, { // Sửa: /matches/
      method: "POST",
      headers: authHeader(),
      // Sửa: Gửi object chứa ai_name, ai_level
      body: JSON.stringify({ ai_name, ai_level, size, first }), 
    });
    return handleResponse(r); // Trả về thông tin trận đấu mới
  }
};

// (Bạn sẽ cần thêm API để lấy danh sách AI)
export const AI = {
  // SỬA LỖI: Dùng endpoint từ file mẫu của bạn
  async list() {
     const r = await fetch(`${API_BASE}/ai/`, { headers: authHeader() }); // Sửa: /ai/
     return handleResponse(r);
  }
}

