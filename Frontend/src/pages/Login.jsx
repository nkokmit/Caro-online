import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { Auth } from "../services/api";
import { TOKEN_KEY } from "../services/config";

export default function Login() {
  const nav = useNavigate();
  const [u, setU] = useState("demo");
  const [p, setP] = useState("demo123");
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState("");
  
  const submit = async (e) => {
    e.preventDefault();
    setErr(""); 
    setLoading(true);
    try {
      const tk = await Auth.login(u, p);
      localStorage.setItem(TOKEN_KEY, tk.access_token);
      nav("/select-mode");
    } catch (e) { setErr("Đăng nhập thất bại"); }
    finally { setLoading(false); }
  };

  return (
    <div className="center">
      <form className="panel" onSubmit={submit}>
        <h2>Login</h2>
        <label>Username</label>
        <input value={u} onChange={e=>setU(e.target.value)} />
        <label>Password</label>
        <input type="password" value={p} onChange={e=>setP(e.target.value)} />
        {err && <div className="error">{err}</div>}
        <button className="btn" disabled={loading}>{loading?"Loading...":"Login"}</button>
      </form>
    </div>
  );
}
