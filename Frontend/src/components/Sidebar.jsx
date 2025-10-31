// src/components/Sidebar.jsx
import { useEffect, useState } from "react";
import { AI } from "../services/api";
import { API_BASE, WS_BASE } from "../services/config";

export default function Sidebar({
  aiName, setAiName,
  aiLevel, setAiLevel,
  boardSize, setBoardSize,
  onNewMatch,
  loading,
  wsConnected,
  match
}) {
  const [catalog, setCatalog] = useState([]);
  const [loadingAI, setLoadingAI] = useState(false);

  useEffect(() => {
    let mounted = true;
    (async () => {
      setLoadingAI(true);
      try {
        const data = await AI.list();
        if (mounted) setCatalog(data);
        if (mounted && data.length && !aiName) setAiName(data[0].name);
      } catch (e) {
        // silent
      } finally {
        setLoadingAI(false);
      }
    })();
    return () => (mounted = false);
  }, []); // load 1 lần

  return (
    <aside className="side">
      <h2>Caro — PvE</h2>

      <div className="form-row">
        <label>API Base</label>
        <input value={API_BASE} readOnly />
      </div>
      <div className="form-row">
        <label>WS</label>
        <input value={`${WS_BASE}/ws/match`} readOnly />
        {match ? <span className={`ws-dot ${wsConnected ? "on" : "off"}`} /> : null}
      </div>

      <div className="form-row">
        <label>AI Name</label>
        <input value={aiName} onChange={(e)=>setAiName(e.target.value)} placeholder="AlphaCaro" />
      </div>

      <div className="form-row">
        <label>Level</label>
        <select value={aiLevel} onChange={(e)=>setAiLevel(e.target.value)}>
          <option value="easy">Easy</option>
          <option value="medium">Medium</option>
          <option value="hard">Hard</option>
        </select>
      </div>

      <div className="form-row">
        <label>Board Size</label>
        <input type="number" min="5" max="25" value={boardSize}
               onChange={(e)=>setBoardSize(parseInt(e.target.value || "15",10))}/>
      </div>

      <div className="form-actions">
        <button className="btn" onClick={onNewMatch} disabled={loading}>
          {loading ? "Creating..." : "New Match"}
        </button>
      </div>

      <div className="note">
        {loadingAI ? "Loading AI catalog…" : `Catalog: ${catalog.length} items`}
      </div>
    </aside>
  );
}
