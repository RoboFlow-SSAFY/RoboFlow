// src/components/GaugeDonut.jsx
import React from "react";

export default function GaugeDonut({
  value = 0,
  unit = "",
  label = "",
  color = "#9fb1ff",
  size = 180,           // ⬅ 기본 크기(픽셀)
  thickness = 12,
  className = "",
}) {
  const cx = size / 2;
  const cy = size / 2;
  const r = cx - thickness - 4;            // 안쪽 여백 조금
  const C = 2 * Math.PI * r;

  const v = Number.isFinite(+value) ? +value : 0;
  const pct = Math.max(0, Math.min(100, v)); // 0~100 가정
  const dash = (pct / 100) * C;

  return (
    <div className={`flex flex-col items-center ${className}`}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        {/* 배경 원 */}
        <circle cx={cx} cy={cy} r={r} fill="none" stroke="#1f2937" strokeWidth={thickness} />
        {/* 진행 원 */}
        <circle
          cx={cx} cy={cy} r={r} fill="none"
          stroke={color} strokeWidth={thickness}
          strokeDasharray={`${dash} ${C - dash}`} strokeLinecap="round"
          transform={`rotate(-90 ${cx} ${cy})`}
        />
        {/* 상단 포인트 */}
        <circle cx={cx} cy={cy - r} r={4} fill={color} />
        {/* 값 */}
        <text
          x="50%" y="52%" textAnchor="middle" dominantBaseline="middle"
          className="fill-slate-100 font-bold"
          style={{ fontSize: size * 0.17 }}
        >
          {Math.round(v)}
          <tspan className="font-medium" style={{ fontSize: size * 0.11 }}>{unit}</tspan>
        </text>
      </svg>
      <div className="mt-2 text-slate-300">{label}</div>
    </div>
  );
}
