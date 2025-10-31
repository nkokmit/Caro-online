import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { AI, Match } from "../services/api";

export default function SelectDiff() {
  const nav = useNavigate();
  const [aiList, setAiList] = useState([]);
  const [aiName, setAiName] = useState("AlphaCaro");
  const [aiLevel, setAiLevel] = useState("medium");
  const [size, setSize] = useState(15);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    (async () => {
      try { setAiList(await AI.list()); } catch {}
    })();
  }, []);

  const start = async () => {
    setLoading(true);
    try {
      const match = await Match.create({ ai_name: aiName, ai_level: aiLevel, size, first: "user" });
      nav(`/play/${match.id}`, { state: { match, aiName, aiLevel, size } });
    } catch (e) { alert(e.message); }
    finally { setLoading(false); }
  };

  return (
    <div className="center">
      <div className="panel">
        <h2>Select Difficulty</h2>

        <label>AI</label>
        <input value={aiName} onChange={e=>setAiName(e.target.value)} list="ai-catalog" />
        <datalist id="ai-catalog">
          {aiList.map(a => <option key={`${a.id}-${a.level}`} value={a.name}>{a.name} ({a.level})</option>)}
        </datalist>

        <label>Level</label>
        <select value={aiLevel} onChange={e=>setAiLevel(e.target.value)}>
          <option value="easy">Easy</option>
          <option value="medium">Medium</option>
          <option value="hard">Hard</option>
        </select>
  
        <label>Board Size</label>
        <input type="number" min="15" max="25" value={size} onChange={e=>setSize(parseInt(e.target.value||"15",10))} />

        <button className="btn" onClick={start} disabled={loading}>{loading?"Starting...":"Start"}</button>
      </div>
    </div>
  );
}
