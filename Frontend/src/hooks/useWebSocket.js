// src/hooks/useWebSocket.js
import { useEffect, useRef, useState } from "react";
import { WS_BASE } from "../services/config";

/**
 * WebSocket hook với:
 * - Heartbeat ping 20s khi OPEN
 * - Auto-reconnect với exponential backoff (tối đa ~30s)
 * - Đóng socket khi unmount để tránh rò rỉ
 * - Trả về { connected, message }
 */
export default function useWebSocket(matchId) {
  const [connected, setConnected] = useState(false);
  const [message, setMessage] = useState(null);

  const wsRef = useRef(null);
  const pingRef = useRef(null);
  const stoppedRef = useRef(false);
  const reconnectAttemptRef = useRef(0);
  const connectTimerRef = useRef(null);

  const clearPing = () => {
    if (pingRef.current) {
      clearInterval(pingRef.current);
      pingRef.current = null;
    }
  };

  const scheduleConnect = () => {
    // Exponential backoff: 0.5s, 1s, 2s, 4s, ... cap 30s
    const attempt = reconnectAttemptRef.current;
    const delay = Math.min(30000, 500 * Math.pow(2, attempt));
    if (connectTimerRef.current) clearTimeout(connectTimerRef.current);
    connectTimerRef.current = setTimeout(() => {
      if (!stoppedRef.current) doConnect();
    }, delay);
  };

  const doConnect = () => {
    if (!matchId) return;
    try {
      const ws = new WebSocket(`${WS_BASE}/ws/match?match_id=${matchId}`);
      wsRef.current = ws;

      ws.onopen = () => {
        setConnected(true);
        reconnectAttemptRef.current = 0; // reset backoff
        clearPing();
        pingRef.current = setInterval(() => {
          try {
            if (ws.readyState === WebSocket.OPEN) ws.send("ping");
          } catch (e) {}
        }, 20000);
      };

      ws.onmessage = (ev) => {
        try {
          const data = JSON.parse(ev.data);
          setMessage(data);
        } catch (e) {
          // Bỏ qua payload không phải JSON
        }
      };

      const onEnd = () => {
        setConnected(false);
        clearPing();
        // Nếu chưa unmount → tái kết nối
        if (!stoppedRef.current) {
          reconnectAttemptRef.current += 1;
          scheduleConnect();
        }
      };

      ws.onerror = onEnd;
      ws.onclose = onEnd;
    } catch (e) {
      setConnected(false);
      scheduleConnect();
    }
  };

  useEffect(() => {
    if (!matchId) return;
    stoppedRef.current = false;
    reconnectAttemptRef.current = 0;
    doConnect();

    return () => {
      stoppedRef.current = true;
      clearPing();
      if (connectTimerRef.current) {
        clearTimeout(connectTimerRef.current);
        connectTimerRef.current = null;
      }
      if (wsRef.current && wsRef.current.readyState <= WebSocket.CLOSING) {
        try { wsRef.current.close(); } catch {}
      }
      wsRef.current = null;
    };
    // chỉ re-run khi matchId đổi
  }, [matchId]);

  return { connected, message };
}
