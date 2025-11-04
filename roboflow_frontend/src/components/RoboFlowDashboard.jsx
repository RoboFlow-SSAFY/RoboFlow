import React, { useEffect, useMemo, useState } from "react";
import CameraTile from "./CameraTile";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell
} from "recharts";

import { fetchKpiBars, fetchEventLogs } from "../api";

/** ---- 공용 스타일/컴포넌트 ---- */
const COLORS = ["#eab308", "#1f2937", "#22c55e", "#94a3b8"]; // amber/slate/green/gray

const Dot = ({ color = "#22c55e" }) => (
  <span className="inline-block h-3 w-3 rounded-full" style={{ backgroundColor: color }} />
);

const IconBolt = () => (
  <svg viewBox="0 0 24 24" className="h-5 w-5" fill="currentColor">
    <path d="M13 2L3 14h7l-1 8 10-12h-7l1-8z" />
  </svg>
);
const IconAlert = () => (
  <svg viewBox="0 0 24 24" className="h-5 w-5" fill="currentColor">
    <path d="M1 21h22L12 2 1 21zm12-3h-2v-2h2v2zm0-4h-2v-4h2v4z" />
  </svg>
);
const IconCheck = () => (
  <svg viewBox="0 0 24 24" className="h-5 w-5" fill="currentColor">
    <path d="M9 16.2l-3.5-3.5L4 14.2 9 19l12-12-1.5-1.5z" />
  </svg>
);

const Placeholder = ({ label }) => (
  <div className="relative h-40 w-full overflow-hidden rounded-xl bg-slate-700/40 ring-1 ring-slate-700">
    <div className="absolute inset-0 grid place-items-center text-sm text-slate-300">{label}</div>
  </div>
);

const KpiItem = ({ label, value }) => (
  <div className="flex items-center justify-between text-slate-300">
    <span className="text-sm text-slate-400">{label}</span>
    <span className="text-lg font-semibold text-white">{value}</span>
  </div>
);

const SectionTitle = ({ children }) => (
  <h3 className="mb-3 text-sm font-semibold tracking-wide text-slate-200">{children}</h3>
);

/** ---- 대시보드 ---- */
export default function RoboFlowDashboard() {
  /** KPI 상태 */
  const [kpi, setKpi] = useState({ bars: [], loading: true, err: null });

  /** EventLog 상태 */
  const [logs, setLogs] = useState({
    content: [],
    page: 0,
    size: 10,
    totalPages: 0,
    loading: true,
    err: null
  });

  /** 마운트 시 데이터 로드 */
  useEffect(() => {
    (async () => {
      try {
        const k = await fetchKpiBars();
        setKpi({ bars: k.bars ?? [], loading: false, err: null });
      } catch (e) {
        setKpi({ bars: [], loading: false, err: e.message || String(e) });
      }
    })();
  }, []);

  useEffect(() => {
    loadLogs(0, 10);
    // eslint-disable-next-line react-hooks/exhaustive-deps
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

  /** KPI 가공: 그래프와 우측 합계 */
  const kpiChartData = useMemo(() => {
    // bars: [{ bucketTime, totalInductorCount, low*, high*, lowDefective*, highDefective* }]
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

  // 인벤토리 도넛 (우측 합계 비율로 매핑)
  const donut1 = useMemo(() => {
    const v = kpiSummary.a || 0;
    const total = (kpiSummary.a + kpiSummary.b) || 1;
    const pct = Math.min(100, Math.round((v / total) * 100));
    return [{ name: "진행", value: pct }, { name: "잔여", value: 100 - pct }];
  }, [kpiSummary]);
  const donut2 = useMemo(() => {
    const v = kpiSummary.b || 0;
    const total = (kpiSummary.a + kpiSummary.b) || 1;
    const pct = Math.min(100, Math.round((v / total) * 100));
    return [{ name: "진행", value: pct }, { name: "잔여", value: 100 - pct }];
  }, [kpiSummary]);

  return (
    <div className="min-h-screen w-full bg-slate-900 p-6 text-slate-100">
      <div className="mx-auto max-w-7xl">
        <div className="mb-6 flex items-end justify-between">
          <h1 className="text-4xl font-extrabold tracking-tight">RoboFlow</h1>
        </div>

        <div className="grid grid-cols-12 gap-5">
          {/* KPI */}
          <div className="col-span-12 rounded-2xl border border-slate-800 bg-slate-850/40 p-5 md:col-span-5">
            <SectionTitle>KPI</SectionTitle>

            {kpi.loading ? (
              <div className="p-6 text-slate-300">불러오는 중…</div>
            ) : kpi.err ? (
              <div className="p-6 text-rose-300">KPI 로드 실패: {kpi.err}</div>
            ) : (
              <div className="grid grid-cols-12 gap-4">
                <div className="col-span-7 min-w-0">{/* ✅ min-w-0로 수축 허용 */}
                  <div className="w-full">
                    <ResponsiveContainer width="100%" height={160}>{/* ✅ 고정 높이 */}
                      <BarChart data={kpiChartData}>
                        <XAxis dataKey="time" stroke="#94a3b8" tick={{ fontSize: 10 }} />
                        <YAxis domain={[0, 0.1]} tickFormatter={(v) => `${Math.round(v * 100)}%`} stroke="#94a3b8" tick={{ fontSize: 10 }} />
                        <Tooltip
                          formatter={(v) => `${Math.round(v * 100)}%`}
                          labelStyle={{ color: '#e2e8f0' }}
                          contentStyle={{ background: '#0f172a', border: '1px solid #334155', color: '#e2e8f0' }}
                        />
                        <Bar dataKey="rate" radius={[6, 6, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>

                <div className="col-span-5 space-y-2">
                  <KpiItem label="총 처리량" value={kpiSummary.total} />
                  <KpiItem label="1번 제품" value={kpiSummary.a} />
                  <KpiItem label="2번 제품" value={kpiSummary.b} />
                  <KpiItem label="불량" value={kpiSummary.def} />
                </div>
              </div>
            )}
          </div>

          {/* AGV 01 */}
          <div className="col-span-12 rounded-2xl border border-slate-800 bg-slate-850/40 p-5 md:col-span-3">
            <div className="mb-2 flex items-center justify-between">
              <SectionTitle>AGV 01</SectionTitle>
              <span className="rounded-md bg-emerald-600/80 px-2 py-1 text-xs font-semibold">정상</span>
            </div>
            <CameraTile title="AGV 01" src="/api/cam/agv1" height={220} />
          </div>

          {/* AGV 02 */}
          <div className="col-span-12 rounded-2xl border border-slate-800 bg-slate-850/40 p-5 md:col-span-4">
            <div className="mb-2 flex items-center justify-between">
              <SectionTitle>AGV 02</SectionTitle>
              <span className="rounded-md bg-amber-600/80 px-2 py-1 text-xs font-semibold">대기</span>
            </div>
            <CameraTile title="AGV 02" src="/api/cam/agv2" height={220} />
          </div>

          {/* Inventory */}
          <div className="col-span-12 space-y-5 md:col-span-4 min-w-0">{/* ✅ */}
            <div className="rounded-2xl border border-slate-800 bg-slate-850/40 p-5">
              <SectionTitle>Inventory</SectionTitle>
              <div className="grid grid-cols-2 gap-4">
                <div className="flex flex-col items-center">
                  <div className="h-28 w-full">
                    <ResponsiveContainer width="100%" height={112}>{/* ✅ */}
                      <PieChart>
                        <Pie data={donut1} dataKey="value" innerRadius={32} outerRadius={52} stroke="none">
                          {donut1.map((_, i) => <Cell key={i} fill={COLORS[i]} />)}
                        </Pie>
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="mt-1 text-sm text-slate-300">{donut1[0].value}%</div>
                  <div className="text-xs text-slate-400">제품 1</div>
                  <div className="text-sm font-semibold text-white">{kpiSummary.a}</div>
                </div>
                <div className="flex flex-col items-center">
                  <div className="h-28 w-full">
                    <ResponsiveContainer width="100%" height={112}>{/* ✅ */}
                      <PieChart>
                        <Pie data={donut2} dataKey="value" innerRadius={32} outerRadius={52} stroke="none">
                          {donut2.map((_, i) => <Cell key={i} fill={[COLORS[2], COLORS[1]][i]} />)}
                        </Pie>
                      </PieChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="mt-1 text-sm text-slate-300">{donut2[0].value}%</div>
                  <div className="text-xs text-slate-400">제품 2</div>
                  <div className="text-sm font-semibold text-white">{kpiSummary.b}</div>
                </div>
              </div>
            </div>

            {/* System Status (더미 유지) */}
            <div className="rounded-2xl border border-slate-800 bg-slate-850/40 p-5">
              <SectionTitle>System Status</SectionTitle>
              <div className="grid grid-cols-2 gap-x-6 gap-y-3 text-sm">
                <div className="flex items-center justify-between"><span className="text-slate-300">Vision Model</span><Dot color="#22c55e" /></div>
                <div className="flex items-center justify-between"><span className="text-slate-300">Camera</span><Dot color="#22c55e" /></div>
                <div className="flex items-center justify-between"><span className="text-slate-300">IR Sensor #1</span><Dot color="#22c55e" /></div>
                <div className="flex items-center justify-between"><span className="text-slate-300">Motor #1</span><Dot color="#22c55e" /></div>
                <div className="flex items-center justify-between"><span className="text-slate-300">IR Sensor #2</span><Dot color="#22c55e" /></div>
                <div className="flex items-center justify-between"><span className="text-slate-300">Motor #2</span><Dot color="#22c55e" /></div>
                <div className="flex items-center justify-between"><span className="text-slate-300">IR Sensor #3</span><Dot color="#ef4444" /></div>
                <div className="flex items-center justify-between"><span className="text-slate-300">Motor #3</span><Dot color="#ef4444" /></div>
              </div>
            </div>
          </div>

          {/* Alerts (더미 유지) */}
          <div className="col-span-12 rounded-2xl border border-slate-800 bg-slate-850/40 p-5 md:col-span-4">
            <SectionTitle>Alert</SectionTitle>
            <div className="space-y-3">
              <div className="flex items-center gap-3 rounded-xl border border-amber-700/40 bg-amber-800/30 p-3 text-amber-200">
                <span className="grid h-8 w-8 place-items-center rounded-lg bg-amber-600/70"><IconBolt /></span>
                <span className="text-sm">카메라 FPS 저하 (11:40)</span>
              </div>
              <div className="flex items-center gap-3 rounded-xl border border-rose-800/40 bg-rose-900/40 p-3 text-rose-200">
                <span className="grid h-8 w-8 place-items-center rounded-lg bg-rose-700/80"><IconAlert /></span>
                <span className="text-sm">카메라 영상 입력 끊김 (11:40)</span>
              </div>
              <div className="flex items-center gap-3 rounded-xl border border-emerald-700/40 bg-emerald-900/30 p-3 text-emerald-200">
                <span className="grid h-8 w-8 place-items-center rounded-lg bg-emerald-700/80"><IconCheck /></span>
                <span className="text-sm">카메라 연결 복구됨 (11:41)</span>
              </div>
            </div>
          </div>
          
          {/* Conveyor */}
            <div className="col-span-12 rounded-2xl border border-slate-800 bg-slate-850/40 p-5 md:col-span-4">
              <div className="mb-2 flex items-center justify-between">
                <SectionTitle>Conveyor</SectionTitle>
                <span className="rounded-md bg-emerald-600/80 px-2 py-1 text-xs font-semibold">정상</span>
              </div>
              <CameraTile title="Conveyor" src="/api/cam/conveyor" height={220} />
            </div>

          {/* Event Log */}
          <div className="col-span-12 rounded-2xl border border-slate-800 bg-slate-850/40 p-5">
            <SectionTitle>Event Log</SectionTitle>

            {logs.loading ? (
              <div className="p-4 text-slate-300">불러오는 중…</div>
            ) : logs.err ? (
              <div className="p-4 text-rose-300">EventLog 로드 실패: {logs.err}</div>
            ) : (
              <>
                <div className="overflow-hidden rounded-xl border border-slate-800">
                  <table className="min-w-full divide-y divide-slate-800 text-sm">
                    <thead className="bg-slate-800/60 text-slate-300">
                      <tr>
                        <th className="px-4 py-3 text-left font-medium">제품명</th>
                        <th className="px-4 py-3 text-left font-medium">위치</th>
                        <th className="px-4 py-3 text-left font-medium">시간</th>
                        <th className="px-4 py-3 text-left font-medium">이벤트</th>
                        <th className="px-4 py-3 text-left font-medium">모듈</th>
                        <th className="px-4 py-3 text-left font-medium">상태</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/80">
                      {logs.content.map((row, i) => (
                        <tr key={i} className="bg-slate-900/40 hover:bg-slate-800/40">
                          <td className="px-4 py-3 text-slate-200">{row.product_name || "-"}</td>
                          <td className="px-4 py-3 text-slate-300">{row.event_location}</td>
                          <td className="px-4 py-3 text-slate-300">{formatDateTime(row.created_at)}</td>
                          <td className="px-4 py-3 text-slate-300">{row.event_content}</td>
                          <td className="px-4 py-3 text-slate-300">{row.module_name}</td>
                          <td className="px-4 py-3">
                            <span className="rounded-md bg-rose-700/30 px-2 py-1 text-xs text-rose-200 ring-1 ring-rose-800/40">
                              오류
                            </span>
                          </td>
                        </tr>
                      ))}
                      {logs.content.length === 0 && (
                        <tr>
                          <td colSpan={6} className="px-4 py-6 text-center text-slate-400">
                            표시할 로그가 없습니다.
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>

                {/* 페이지네이션 */}
                <div className="mt-3 flex items-center justify-end gap-2">
                  <button
                    className="rounded-md border border-slate-700 px-3 py-1 text-sm text-slate-200 disabled:opacity-40"
                    onClick={() => loadLogs(Math.max(0, logs.page - 1), logs.size)}
                    disabled={logs.page <= 0}
                  >
                    이전
                  </button>
                  <span className="text-sm text-slate-300">
                    {logs.page + 1} / {Math.max(1, logs.totalPages)}
                  </span>
                  <button
                    className="rounded-md border border-slate-700 px-3 py-1 text-sm text-slate-200 disabled:opacity-40"
                    onClick={() => loadLogs(Math.min((logs.totalPages || 1) - 1, logs.page + 1), logs.size)}
                    disabled={logs.page + 1 >= logs.totalPages}
                  >
                    다음
                  </button>
                </div>
              </>
            )}
          </div>

        </div>
      </div>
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
  } catch { return ''; }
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
  } catch { return ''; }
}
