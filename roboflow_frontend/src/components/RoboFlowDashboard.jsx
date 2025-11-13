// src/components/RoboFlowDashboard.jsx
import React, { useEffect, useMemo, useState } from "react";
import CameraTile from "./CameraTile";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer
} from "recharts";

import { fetchKpiBars, fetchEventLogs } from "../api";
import { fetchEnvironment } from "../api/environment";
import { fetchSystemStatus } from "../api/system";

import GaugeDonut from "./GaugeDonut";
import StatusDot from "./StatusDot";

/** ---- 공용 스타일 ---- */
const SectionTitle = ({ children }) => (
  <h3 className="mb-4 text-lg md:text-xl font-semibold tracking-wide text-slate-200">
    {children}
  </h3>
);
const KpiItem = ({ label, value }) => (
  <div className="flex items-center justify-between py-1.5 md:py-2">
    <span className="text-sm md:text-base text-slate-400">{label}</span>
    <span className="text-xl md:text-2xl font-bold text-white">{value}</span>
  </div>
);

/** ---- 대시보드 ---- */
export default function RoboFlowDashboard() {
  // KPI
  const [kpi, setKpi] = useState({ bars: [], loading: true, err: null });

  // 환경(온/습도)
  const [env, setEnv] = useState({ temperatureC: 0, humidityPct: 0, loading: true, err: null });

  // 시스템 상태
  const [sys, setSys] = useState({ data: null, loading: true, err: null });

  // 이벤트 로그
  const [logs, setLogs] = useState({
    content: [],
    page: 0,
    size: 10,
    totalPages: 0,
    loading: true,
    err: null
  });

  /** 초기 로딩 */
  useEffect(() => {
    (async () => {
      try {
        const k = await fetchKpiBars();
        setKpi({ bars: k.bars ?? [], loading: false, err: null });
      } catch (e) {
        setKpi({ bars: [], loading: false, err: e.message || String(e) });
      }
    })();

    (async () => {
      try {
        const e = await fetchEnvironment();
        const toNumber = (s) => {
          if (typeof s !== 'string') return Number(s ?? 0);
          const m = s.match(/-?\d+(\.\d+)?/);
          return m ? Number(m[0]) : 0;
        };
        setEnv({
          temperatureC: toNumber(e.temperature),
          humidityPct: toNumber(e.humidity),
          loading: false,
          err: null,
        });
      } catch (err) {
        setEnv({ temperatureC: 0, humidityPct: 0, loading: false, err: err.message || String(err) });
      }
    })();

    (async () => {
      try {
        const s = await fetchSystemStatus();
        setSys({ data: s, loading: false, err: null });
      } catch (err) {
        setSys({ data: null, loading: false, err: err.message || String(err) });
      }
    })();

    loadLogs(0, 10);
  }, []);

  async function loadLogs(page = 0, size = 10) {
    try {
      const r = await fetchEventLogs({ page, size });
      setLogs({
        content: r.content ?? [],
        page: r.page ?? page,
        size: r.size ?? size,
        totalPages: r.totalPages ?? 0,
        loading: false,
        err: null
      });
    } catch (e) {
      setLogs((prev) => ({ ...prev, loading: false, err: e.message || String(e) }));
    }
  }

  /** KPI 가공 */
  const kpiChartData = useMemo(() => {
    return (kpi.bars ?? []).map((b) => {
      const totalDef = (b.lowDefectiveInductorCount || 0) + (b.highDefectiveInductorCount || 0);
      const totalCnt = b.totalInductorCount || 0;
      const rate = totalCnt > 0 ? totalDef / totalCnt : 0;
      const label = formatHHmm(b.bucketTime);
      return { time: label, rate, totalCnt, totalDef, a: b.highInductorCount || 0, b: b.lowInductorCount || 0 };
    });
  }, [kpi.bars]);

  const kpiSummary = useMemo(() => {
    const sum = kpiChartData.reduce(
      (acc, cur) => {
        acc.total += cur.totalCnt;
        acc.a += cur.a;
        acc.b += cur.b;
        acc.def += cur.totalDef;
        return acc;
      },
      { total: 0, a: 0, b: 0, def: 0 }
    );
    return sum;
  }, [kpiChartData]);

  /** 레이아웃 파라미터(높이 통일) */
  const CAM_HEIGHT = 300;       // 상단 카메라 3칸 높이 통일
  const KPI_CHART_H = 280;      // KPI 차트 영역 높이(세로 여유)
  const GAUGE_WRAP = "w-[220px] max-w-full"; // 게이지 크기(원 조금 줄여서 고정 폭)

  return (
    <div className="min-h-screen w-full bg-slate-900 p-6 md:p-8 text-slate-100">
      <div className="mx-auto w-full max-w-[1600px] 2xl:max-w-[1800px]">
        <div className="mb-6">
          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight">RoboFlow</h1>
        </div>

        {/* ---------- 1행: 카메라 3칸(같은 크기) ---------- */}
        <div className="grid grid-cols-12 gap-5">
          <Card className="col-span-12 md:col-span-6 xl:col-span-4">
            <div className="mb-3 flex items-center justify-between">
              <SectionTitle>AGV 01</SectionTitle>
              <Badge ok>정상</Badge>
            </div>
            <CameraTile title="AGV 01" src="/api/cam/agv1" height={CAM_HEIGHT} />
          </Card>

          <Card className="col-span-12 md:col-span-6 xl:col-span-4">
            <div className="mb-3 flex items-center justify-between">
              <SectionTitle>AGV 02</SectionTitle>
              <Badge warn>대기</Badge>
            </div>
            <CameraTile title="AGV 02" src="/api/cam/agv2" height={CAM_HEIGHT} />
          </Card>

          <Card className="col-span-12 md:col-span-12 xl:col-span-4">
            <div className="mb-3 flex items-center justify-between">
              <SectionTitle>Conveyor</SectionTitle>
              <Badge ok>정상</Badge>
            </div>
            <CameraTile title="Conveyor" src="/api/cam/conveyor" height={CAM_HEIGHT} />
          </Card>
        </div>

        {/* ---------- 2행: KPI / Environment / System Status ---------- */}
        <div className="mt-5 grid grid-cols-12 gap-5">
          {/* KPI : 넓게(좌 1/2), 세로 여유 + 큰 글꼴 + 간격 */}
          <Card className="col-span-12 xl:col-span-6">
            <SectionTitle>KPI</SectionTitle>
            {kpi.loading ? (
              <div className="p-8 text-slate-300">불러오는 중…</div>
            ) : kpi.err ? (
              <div className="p-8 text-rose-300">KPI 로드 실패: {kpi.err}</div>
            ) : (
              <div className="grid grid-cols-12 gap-6">
                <div className="col-span-12 lg:col-span-8 min-w-0">
                  <div className={`h-[${KPI_CHART_H}px] md:h-[${KPI_CHART_H + 40}px]`}>
                    <ResponsiveContainer width="100%" height={KPI_CHART_H}>
                      <BarChart data={kpiChartData}>
                        <XAxis dataKey="time" stroke="#94a3b8" tick={{ fontSize: 12 }} />
                        <YAxis
                          domain={[0, 0.1]}
                          tickFormatter={(v) => `${Math.round(v * 100)}%`}
                          stroke="#94a3b8"
                          tick={{ fontSize: 12 }}
                        />
                        <Tooltip
                          formatter={(v) => `${Math.round(v * 100)}%`}
                          labelStyle={{ color: '#e2e8f0' }}
                          contentStyle={{ background: '#0f172a', border: '1px solid #334155', color: '#e2e8f0' }}
                        />
                        <Bar dataKey="rate" radius={[8, 8, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
                <div className="col-span-12 lg:col-span-4">
                  <div className="space-y-2 md:space-y-3">
                    <KpiItem label="총 처리량" value={kpiSummary.total} />
                    <KpiItem label="1번 제품" value={kpiSummary.a} />
                    <KpiItem label="2번 제품" value={kpiSummary.b} />
                    <KpiItem label="불량" value={kpiSummary.def} />
                  </div>
                </div>
              </div>
            )}
          </Card>

          {/* Environment : 게이지 원 살짝 줄여 균형 */}
          <Card className="col-span-12 md:col-span-6 xl:col-span-3">
            <SectionTitle>environment</SectionTitle>
            {env.loading ? (
              <div className="p-8 text-slate-300">불러오는 중…</div>
            ) : env.err ? (
              <div className="p-8 text-rose-300">환경값 로드 실패: {env.err}</div>
            ) : (
              <div className="flex items-center gap-8">
                <div className={GAUGE_WRAP}>
                  <GaugeDonut value={env.temperatureC} unit="°" label="온도" color="#9fb1ff" />
                </div>
                <div className={GAUGE_WRAP}>
                  <GaugeDonut value={env.humidityPct} unit=" %" label="습도" color="#9fb1ff" />
                </div>
              </div>
            )}
          </Card>

          {/* System Status */}
          <Card className="col-span-12 md:col-span-6 xl:col-span-3">
            <SectionTitle>System Status</SectionTitle>
            {sys.loading ? (
              <div className="p-6 text-slate-300">불러오는 중…</div>
            ) : sys.err ? (
              <div className="p-6 text-rose-300">상태 로드 실패: {sys.err}</div>
            ) : (
              <div className="grid grid-cols-2 gap-x-6 gap-y-3 text-base">
                <Row label="Vision Model" value={sys.data?.visionModel} />
                <Row label="Camera"       value={sys.data?.camera} />
                <Row label="IR Sensor #1" value={sys.data?.ir1} />
                <Row label="Motor #1"     value={sys.data?.motor1} />
                <Row label="IR Sensor #2" value={sys.data?.ir2} />
                <Row label="Motor #2"     value={sys.data?.motor2} />
                <Row label="IR Sensor #3" value={sys.data?.ir3} />
                <Row label="Motor #3"     value={sys.data?.motor3} />
              </div>
            )}
          </Card>
        </div>

        {/* ---------- 3행: Event Log(전체 폭) ---------- */}
        <Card className="mt-5">
          <SectionTitle>Event Log</SectionTitle>
          {logs.loading ? (
            <div className="p-4 text-slate-300">불러오는 중…</div>
          ) : logs.err ? (
            <div className="p-4 text-rose-300">EventLog 로드 실패: {logs.err}</div>
          ) : (
            <>
              <div className="overflow-hidden rounded-xl border border-slate-800">
                <table className="min-w-full divide-y divide-slate-800 text-base">
                  <thead className="bg-slate-800/60 text-slate-300">
                    <tr>
                      <th className="px-5 py-4 text-left font-semibold">제품명</th>
                      <th className="px-5 py-4 text-left font-semibold">위치</th>
                      <th className="px-5 py-4 text-left font-semibold">시간</th>
                      <th className="px-5 py-4 text-left font-semibold">이벤트</th>
                      <th className="px-5 py-4 text-left font-semibold">모듈</th>
                      <th className="px-5 py-4 text-left font-semibold">상태</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/80">
                    {logs.content.map((row, i) => (
                      <tr key={i} className="bg-slate-900/40 hover:bg-slate-800/40">
                        <td className="px-5 py-4 text-slate-200">{row.product_name || "-"}</td>
                        <td className="px-5 py-4 text-slate-300">{row.event_location}</td>
                        <td className="px-5 py-4 text-slate-300">{formatDateTime(row.created_at)}</td>
                        <td className="px-5 py-4 text-slate-300">{row.event_content}</td>
                        <td className="px-5 py-4 text-slate-300">{row.module_name}</td>
                        <td className="px-5 py-4">
                          <span className="rounded-md bg-rose-700/30 px-2.5 py-1 text-xs md:text-sm text-rose-200 ring-1 ring-rose-800/40">
                            오류
                          </span>
                        </td>
                      </tr>
                    ))}
                    {logs.content.length === 0 && (
                      <tr>
                        <td colSpan={6} className="px-5 py-8 text-center text-slate-400">
                          표시할 로그가 없습니다.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>

              <div className="mt-4 flex items-center justify-end gap-3">
                <button
                  className="rounded-md border border-slate-700 px-4 py-2 text-sm md:text-base text-slate-200 disabled:opacity-40"
                  onClick={() => loadLogs(Math.max(0, logs.page - 1), logs.size)}
                  disabled={logs.page <= 0}
                >
                  이전
                </button>
                <span className="text-sm md:text-base text-slate-300">
                  {logs.page + 1} / {Math.max(1, logs.totalPages)}
                </span>
                <button
                  className="rounded-md border border-slate-700 px-4 py-2 text-sm md:text-base text-slate-200 disabled:opacity-40"
                  onClick={() => loadLogs(Math.min((logs.totalPages || 1) - 1, logs.page + 1), logs.size)}
                  disabled={logs.page + 1 >= logs.totalPages}
                >
                  다음
                </button>
              </div>
            </>
          )}
        </Card>
      </div>
    </div>
  );
}

/** ---- 보조 컴포넌트 ---- */
function Card({ className = "", children }) {
  return (
    <div className={`rounded-2xl border border-slate-800 bg-slate-850/40 p-6 ${className}`}>{children}</div>
  );
}
function Badge({ ok, warn, children }) {
  const cls = ok
    ? "bg-emerald-600/80"
    : warn
    ? "bg-amber-600/80"
    : "bg-slate-600/70";
  return <span className={`rounded-md px-2.5 py-1 text-xs font-semibold ${cls}`}>{children}</span>;
}
function Row({ label, value }) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-slate-300">{label}</span>
      <StatusDot status={value} />
    </div>
  );
}

/** ---- 유틸 ---- */
function formatHHmm(isoLike) {
  try {
    const d = new Date(isoLike);
    const hh = `${d.getHours()}`.padStart(2, '0');
    const mm = `${d.getMinutes()}`.padStart(2, '0');
    return `${hh}:${mm}`;
  } catch { return ""; }
}
function formatDateTime(isoLike) {
  try {
    const d = new Date(isoLike);
    const yyyy = d.getFullYear();
    const MM = `${d.getMonth() + 1}`.padStart(2, '0');
    const dd = `${d.getDate()}`.padStart(2, '0');
    const hh = `${d.getHours()}`.padStart(2, '0');
    const mm = `${d.getMinutes()}`.padStart(2, '0');
    const ss = `${d.getSeconds()}`.padStart(2, '0');
    return `${yyyy}-${MM}-${dd} ${hh}:${mm}:${ss}`;
  } catch { return ""; }
}
