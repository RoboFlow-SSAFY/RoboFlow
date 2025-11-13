import React from "react";

/**
 * status 문자열/불리언을 받아 점 색상 표시
 * 예) "OK", "ONLINE", "RUNNING", true  -> 초록
 *     "WARN", "DEGRADED"               -> 주황
 *     "ERROR", "OFFLINE", false        -> 빨강
 *     그 외/없음                         -> 회색
 */
export default function StatusDot({ status }) {
  const s = String(status ?? "").toUpperCase();
  let bg = "bg-slate-500";
  let label = String(status ?? "-");

  if (s === "OK" || s === "ONLINE" || s === "RUNNING" || s === "NORMAL" || s === "TRUE" || status === true) {
    bg = "bg-emerald-500";
  } else if (s === "WARN" || s === "DEGRADED") {
    bg = "bg-amber-500";
  } else if (s === "ERROR" || s === "OFFLINE" || s === "FALSE" || status === false) {
    bg = "bg-rose-500";
  }

  return (
    <div className="flex items-center gap-2">
      <span className={`inline-block h-3 w-3 rounded-full ${bg}`} />
      <span className="text-slate-300 text-sm">{label}</span>
    </div>
  );
}
