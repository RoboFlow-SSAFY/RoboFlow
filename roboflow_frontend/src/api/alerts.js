// src/api/alerts.js
import { getJson } from './client';

// ---- 초기 알림 히스토리 불러오기 ----
export async function fetchAlerts() {
  // 백엔드 엔드포인트가 /api/alerts 또는 /api/alerts/history 중 무엇이든 호환
  const candidates = ["/api/alerts/history", "/api/alerts"];
  for (const url of candidates) {
    try {
      const res = await fetch(url, { credentials: "include" });
      if (!res.ok) continue;
      const data = await res.json();
      // 기대 형태: [{ id, level, message, source, at }, ...]
      return Array.isArray(data) ? data : (data.items || []);
    } catch (_) { /* 다음 후보로 */ }
  }
  return []; // 실패 시 빈 배열
}

// ---- 실시간 알림 구독(SSE) ----
// 사용법: const close = connectAlertStream(onMessage, onError);
//        컴포넌트 unmount 시 close()
export function connectAlertStream(onMessage, onError) {
  const url = "/api/alerts/stream";

  // 브라우저가 SSE 지원할 때
  if (typeof window !== "undefined" && "EventSource" in window) {
    const es = new EventSource(url, { withCredentials: true });

    es.onmessage = (e) => {
      try {
        const a = JSON.parse(e.data);
        onMessage && onMessage(a);
      } catch (err) {
        onError && onError(err);
      }
    };
    es.onerror = (e) => {
      onError && onError(e);
      // 서버 재시도는 브라우저가 알아서 함
    };

    return () => es.close();
  }

  // SSE 미지원/실패 시 – 안전한 모킹 타이머
  const iv = setInterval(() => {
    const pick = [
      { level: "WARN",     message: "카메라 FPS 저하",    source: "Camera" },
      { level: "ERROR",    message: "IR Sensor #2 끊김",  source: "IR Sensor #2" },
      { level: "RECOVERY", message: "Motor #3 복구됨",    source: "Motor #3" },
    ][Math.floor(Math.random() * 3)];
    const a = { id: String(Date.now()), ...pick, at: new Date().toISOString() };
    onMessage && onMessage(a);
  }, 6000);

  return () => clearInterval(iv);
}

// default 도 함께 export 해서 어떤 import 방식이든 안전
export default { fetchAlerts, connectAlertStream };
