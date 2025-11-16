import { useEffect, useRef, useState } from "react";
import { WS_BASE } from "../services/config";

export default function useWebSocket(matchId) {
  const [connected, setConnected] = useState(false);
  const [message, setMessage] = useState(null);

  const wsRef = useRef(null);
  const retryTimerRef = useRef(null);
  const stoppedRef = useRef(false);

  const RETRY_MS = 1500; 

  const clearRetry = () => {
    if (retryTimerRef.current) {
      clearTimeout(retryTimerRef.current);
      retryTimerRef.current = null;
    }
  };

  const scheduleReconnect = () => {
    clearRetry();
    retryTimerRef.current = setTimeout(() => {
      if (!stoppedRef.current) connect();
    }, RETRY_MS);
  };

  const connect = () => {
    if (!matchId) return;
    try {
      const ws = new WebSocket(`${WS_BASE}/ws/match?match_id=${matchId}`);
      wsRef.current = ws;

      ws.onopen = () => {
        setConnected(true);
        clearRetry();
      };

      ws.onmessage = (ev) => {
        try {
          setMessage(JSON.parse(ev.data));
        } catch {
        
        }
      };

      const end = () => {
        setConnected(false);
        if (!stoppedRef.current) scheduleReconnect();
      };

      ws.onerror = end;
      ws.onclose = end;
    } catch {
      setConnected(false);
      scheduleReconnect();
    }
  };

  useEffect(() => {
    if (!matchId) return;
    stoppedRef.current = false;
    connect();

    return () => {
      stoppedRef.current = true;
      clearRetry();
      try { wsRef.current?.close(); } catch {}
      wsRef.current = null;
    };
  }, [matchId]);

  return { connected, message };
}
