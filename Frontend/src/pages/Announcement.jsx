import { useLocation, useNavigate, useParams } from "react-router-dom";

export default function Announcement() {
  const { id } = useParams();
  const nav = useNavigate();
  const { state } = useLocation();
  const winner = state?.winner ?? "unknown";

  return (
    <div className="center">
      <div className="panel">
        <h2>Result</h2>
        <p>Match #{id}</p>
        <p><b>Winner: {winner}</b></p>
        <div className="row">
          <button className="btn" onClick={() => nav("/select-diff")}>Play Again</button>
          <button className="btn" onClick={() => nav("/select-mode")}>Exit</button>
        </div>
      </div>
    </div>
  );
}
