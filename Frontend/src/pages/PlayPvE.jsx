import { useEffect, useState, useRef, useCallback } from "react";
import { useLocation, useNavigate, useParams } from "react-router-dom";
import { Match } from "../services/api";
import useWebSocket from "../hooks/useWebSocket";
import Board from "../components/Board";

const emptyBoard = (n) => Array.from({ length: n }, () => Array.from({ length: n }, () => ""));


export default function PlayPvE() {
  const { id } = useParams();
  const nav = useNavigate();
  const state = useLocation().state || {};
  const size = state.size || 15;

  const [board, setBoard] = useState(emptyBoard(size));
  const [turn, setTurn] = useState("user");
  const [winner, setWinner] = useState(null);
  const [submitting, setSubmitting] = useState(false);
  
  const { connected, message } = useWebSocket(Number(id));
  
  
  useEffect(() => {
    (async () => {
      try {
        const b = await Match.getBoard(id);
        setBoard(b.board);
        setTurn(b.turn || "user");
      } catch (e) {
        console.error("Failed to fetch board:", e);
      }
    })();
  }, [id]);
  useEffect(() => {
    if (!message) return;

    if (message.board) {
      setBoard(message.board);
    }

    if (typeof message.winner !== "undefined" && message.winner !== null) {
      setWinner(message.winner);
      setTimeout(() => nav(`/announcement/${id}`, { state: { winner: message.winner, total: null }}), 300);
    }
    
    if (message.turn) setTurn(message.turn);
  
  }, [message, id, nav]);


  const onCellClick = useCallback(async (r, c) => {
 
    if (winner || submitting || turn !== "user") return;
    if (board[r][c]) return;

    setSubmitting(true);
    try {
     
      const newBoard = board.map((row, ri) => 
        row.map((cell, ci) => (ri === r && ci === c ? "X" : cell))
      );
 
      await Match.userMove(id, {
        board: newBoard,
      });
      
 

    } catch (e) {
      console.error("Move failed:", e.message);
    
      setTurn("user");
    }
    finally {
      setSubmitting(false); 
    }
  }, [board, id, submitting, turn, winner]);
  
  return (
    <div className="page">
      <div className="toolbar">
        <div>Match #{id}</div>
        <div>Turn: <b>{turn}</b>{connected ? " • WS" : " • WS off"}</div>
        {winner && <div>Winner: <b>{winner}</b></div>}
      </div>
      <Board 
        board={board} 
        onCellClick={onCellClick} 
        disabled={!!winner || submitting || turn !== "user"}
      />
    </div>
  );
}