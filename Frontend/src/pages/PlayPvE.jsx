// src/pages/PlayPvE.jsx
import { useEffect, useState, useRef } from "react";
import { useLocation, useNavigate, useParams } from "react-router-dom";
import { Match } from "../services/api";
import useWebSocket from "../hooks/useWebSocket";
import Board from "../components/Board";

const emptyBoard = (n) =>
  Array.from({ length: n }, () => Array.from({ length: n }, () => ""));

export default function PlayPvE() {
  const { id } = useParams();
  const nav = useNavigate();
  const state = useLocation().state || {};
  const fallbackSize = state.size || 15;

  const [board, setBoard] = useState(emptyBoard(fallbackSize));
  const [turn, setTurn] = useState("user");
  const [winner, setWinner] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  const [loading, setLoading] = useState(true);
  const [err, setErr] = useState(null);

  const { connected, message } = useWebSocket(Number(id));
  const lastSeq = useRef(-1);


  useEffect(() => {
    let alive = true;
    const ac = new AbortController();

    (async () => {
      try {
        setLoading(true);
        setErr(null);
        const b = await Match.getBoard(id, { signal: ac.signal });
   
        if (!alive) return;

  
        if (typeof b.seq === "number" && b.seq > lastSeq.current) {
          setBoard(b.board);
          lastSeq.current = b.seq;
 
          if (Array.isArray(b.board)) {
            const n = b.board.length;
            if (n && n !== board.length) {
      
              setBoard(b.board);
            }
          }
        }
      } catch (e) {
        if (e?.name !== "AbortError") {
          console.error("Failed to fetch board:", e);
          setErr("Không thể tải trạng thái ván đấu.");
        }
      } finally {
        if (alive) setLoading(false);
      }
    })();

    return () => {
      alive = false;
      ac.abort();
    
      lastSeq.current = -1;
      setWinner(null);
      setTurn("user");
    };
  }, [id]); // chạy lại khi id thay đổi


  useEffect(() => {
    if (!message) return;

    // Nếu server gửi thông báo lỗi
    if (message?.type === "error" && message?.message) {
      console.warn("[WS error]", message.message);
      setErr(message.message);
    }


    if (typeof message.seq === "number") {
      if (message.seq <= lastSeq.current) {
       ;
        return;
      }
      lastSeq.current = message.seq;
    } else {

      lastSeq.current += 1;
    }

 
    if (message.board) setBoard(message.board);

    if (typeof message.winner !== "undefined" && message.winner !== null) {
      setWinner(message.winner);
      setTimeout(
        () => nav(`/announcement/${id}`, { state: { winner: message.winner, total: null } }),
        300
      );
    }

    // Cập nhật lượt
    if (message.by) {
      setTurn(message.by === "user" ? "ai" : "user");
    }
  }, [message, id, nav]);

  async function onCellClick(r, c) {
    if (winner || submitting || turn !== "user" || loading) return;
    if (board[r]?.[c]) return;

    setSubmitting(true);
    setErr(null);
    try {
      await Match.userMove(id, { r, c });
    } catch (e) {
      console.error("Move failed:", e);
      setErr(e?.message || "Gửi nước đi thất bại.");
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <div className="page">
        <h1>Loading match...</h1>
      </div>
    );
  }

  return (
    <div className="page">
      <div className="toolbar">
        <div>Match #{id}</div>
        <div>
          Turn: <b>{turn}</b> {connected ? " • WS" : " • WS off"}
        </div>
        {winner && (
          <div>
            Winner: <b>{winner}</b>
          </div>
        )}
        {err && <div className="error" role="alert">⚠ {err}</div>}
      </div>

      <Board
        board={board}
        onCellClick={onCellClick}
        disabled={!!winner || submitting || turn !== "user" || loading}
      />
    </div>
  );
}
