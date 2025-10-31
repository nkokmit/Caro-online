import { useNavigate } from "react-router-dom";

export default function SelectMode() {
  const nav = useNavigate();
  return (
    <div className="center">
      <div className="panel">
        <h2>Select Mode</h2>
        <button className="btn" onClick={() => nav("/select-diff")}>Play PvE</button>
      </div>
    </div>
  );
}
