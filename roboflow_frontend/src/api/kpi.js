// src/api/kpi.js
import getJson from "./client";

const BASE = (process.env.REACT_APP_API_BASE || "http://localhost:8080").replace(/\/+$/,"");

// 초기 그래프용
export async function fetchKpiBars() {
  return getJson("/api/kpi/bars");
}

// 실시간 SSE 구독
export function connectKpiStream(onKpi) {
  const es = new EventSource(`${BASE}/api/kpi/stream`);
  const handler = (ev) => {
    try { onKpi(JSON.parse(ev.data)); } catch {}
  };
  es.addEventListener("kpi", handler);
  // (선택) ping 로그
  es.addEventListener("ping", () => {});
  return () => es.close();
}
