import { useEffect, useRef, useState } from "react";

export default function CameraTile({ title, src, height = 220 }) {
  const [url, setUrl] = useState(src);
  const [failCount, setFailCount] = useState(0);
  const timerRef = useRef(null);

  // 정상 동작 중엔 15초마다 가볍게 새로고침
  useEffect(() => {
    if (failCount > 0) return; // 실패 중엔 백오프 루틴이 대신 동작
    timerRef.current = setInterval(() => setUrl(`${src}?t=${Date.now()}`), 15000);
    return () => clearInterval(timerRef.current);
  }, [src, failCount]);

  // 오류 발생 시 지수 백오프 재시도
  const handleError = () => {
    clearInterval(timerRef.current);
    const next = Math.min(30, Math.pow(2, failCount) || 1); // 1,2,4,8,16,30
    setFailCount((c) => Math.min(30, (c || 0) + 1));
    setTimeout(() => setUrl(`${src}?t=${Date.now()}`), next * 1000);
  };

  // 프레임이 오면 실패 카운터 리셋(일부 브라우저는 onLoad가 img에 잘 안들어오지만 넣어둠)
  const handleLoad = () => setFailCount(0);

  return (
    <div>
      <img
        src={url}
        alt={title}
        onError={handleError}
        onLoad={handleLoad}
        style={{ width: "100%", height, objectFit: "cover", borderRadius: 12 }}
        className="ring-1 ring-slate-800"
      />
      {failCount > 0 && (
        <div className="mt-2 text-xs text-slate-400">
          연결 재시도 중… (백오프 {Math.min(30, Math.pow(2, failCount - 1))}s)
        </div>
      )}
    </div>
  );
}
