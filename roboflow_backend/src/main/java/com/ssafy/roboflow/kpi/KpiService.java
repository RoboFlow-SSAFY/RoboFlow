// src/main/java/com/ssafy/roboflow/kpi/KpiService.java
package com.ssafy.roboflow.kpi;

import org.springframework.stereotype.Service;

import java.time.*;
import java.util.*;
import java.util.concurrent.ConcurrentLinkedDeque;

@Service
public class KpiService {

    // 버킷 크기(분 단위) & 유지할 버킷 개수
    private static final int BUCKET_MINUTES = 1;  // 필요하면 5, 10 등으로 변경 가능
    private static final int MAX_BUCKETS = 5;     // 최근 5개 버킷 유지

    // 최근 N분 동안의 버킷(시간대별 카운트)
    private final Deque<KpiBucket> buckets = new ConcurrentLinkedDeque<>();

    // 마지막 이벤트 시각 (헬스 체크용)
    private Instant lastEventTime;

    private Instant floorToBucket(Instant ts) {
        ZonedDateTime z = ts.atZone(ZoneId.systemDefault());
        int minute = z.getMinute() / BUCKET_MINUTES * BUCKET_MINUTES;

        ZonedDateTime floored = z
                .withSecond(0)
                .withNano(0)
                .withMinute(minute);

        return floored.toInstant();
    }

    /**
     * AI 서버에서 code/ts 들어왔을 때 호출.
     */
    public synchronized void applyEvent(String code, Instant ts) {
        if (code == null) return;

        // 대문자로 정규화 (a0, A0 섞여 들어와도 처리)
        String normalized = code.trim().toUpperCase();

        Instant key = floorToBucket(ts);
        KpiBucket bucket = buckets.stream()
                .filter(b -> b.getBucketStart().equals(key))
                .findFirst()
                .orElseGet(() -> {
                    KpiBucket nb = new KpiBucket(key);
                    buckets.addLast(nb);
                    // 오래된 버킷 제거
                    while (buckets.size() > MAX_BUCKETS) {
                        buckets.pollFirst();
                    }
                    return nb;
                });

        bucket.inc(normalized);
        this.lastEventTime = ts;
    }

    /**
     * 현재까지 전체 합계 스냅샷.
     */
    public synchronized KpiDto snapshotTotal() {
        int a0 = 0, a1 = 0, b0 = 0, b1 = 0;

        for (KpiBucket b : buckets) {
            a0 += b.getA0();
            a1 += b.getA1();
            b0 += b.getB0();
            b1 += b.getB1();
        }

        Long tsMillis = (lastEventTime != null) ? lastEventTime.toEpochMilli() : null;

        return KpiDto.builder()
                .a0(a0)
                .a1(a1)
                .b0(b0)
                .b1(b1)
                .ts(tsMillis)
                .build();
    }

    /**
     * System Status 패널용 헬스 체크.
     * 최근 timeoutSeconds 안에 이벤트가 하나라도 들어왔으면 true.
     */
    public synchronized boolean isHealthy(long timeoutSeconds) {
        if (lastEventTime == null) {
            return false;
        }
        Instant now = Instant.now();
        return lastEventTime.isAfter(now.minusSeconds(timeoutSeconds));
    }

    // ⚠ 그래프 완전히 안 쓸 거라면 아래 getBars()는 안 써도 되지만,
    // 혹시 나중을 위해 남겨두고 싶으면 그대로 둘 수 있음.
    public synchronized List<Map<String, Object>> getBars() {
        List<Map<String, Object>> out = new ArrayList<>();
        for (KpiBucket b : buckets) {
            int a0 = b.getA0(), a1 = b.getA1(), b0 = b.getB0(), b1 = b.getB1();
            int total = a0 + a1 + b0 + b1;
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("bucketTime", b.getBucketStart().toString());
            row.put("a0", a0);
            row.put("a1", a1);
            row.put("b0", b0);
            row.put("b1", b1);
            row.put("totalInductorCount", total);
            row.put("lowDefectiveInductorCount", b1);
            row.put("highDefectiveInductorCount", a1);
            row.put("highInductorCount", a0 + a1);
            row.put("lowInductorCount", b0 + b1);
            out.add(row);
        }
        return out;
    }
}
