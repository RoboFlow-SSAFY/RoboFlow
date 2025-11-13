// src/api/environment.js
import getJson from "./client";

export async function fetchEnvironment() {
  console.log("fetchEnvironment called");
  const raw = await getJson("/api/environment");
  // 백엔드가 문자열로 줄 수도 있으니 정규화
  const temperatureC =
    typeof raw.temperatureC === "number"
      ? raw.temperatureC
      : parseFloat(String(raw.temperature ?? raw.temperatureC ?? "").replace(/[^\d.]/g, "")) || 0;

  const humidityPct =
    typeof raw.humidityPct === "number"
      ? raw.humidityPct
      : parseFloat(String(raw.humidity ?? raw.humidityPct ?? "").replace(/[^\d.]/g, "")) || 0;

  const data = { temperatureC, humidityPct };
  console.log("Normalized environment:", data);
  return data;
}
export default fetchEnvironment;
