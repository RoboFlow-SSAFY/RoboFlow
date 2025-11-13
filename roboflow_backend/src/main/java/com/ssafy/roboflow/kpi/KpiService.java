// com/ssafy/roboflow/kpi/KpiService.java
package com.ssafy.roboflow.kpi;

import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.*;
import java.util.*;
import java.util.concurrent.ConcurrentLinkedDeque;

@Service
@RequiredArgsConstructor
public class KpiService {

    // 버킷 크기(분) & 개수
    private static final int BUCKET_MINUTES = 1;  // 필요시 5, 10 등으로 변경
    private static final int MAX_BUCKETS = 5;     // 최근 5개 막대

    private final Deque<KpiBucket> buckets = new ConcurrentLinkedDeque<>();

    private Instant floorToBucket(Instant ts) {
        ZonedDateTime z = ts.atZone(ZoneId.systemDefault());
        int minute = z.getMinute() / BUCKET_MINUTES * BUCKET_MINUTES;
        ZonedDateTime floored = z.withSecond(0).withNano(0).withMinute(minute);
        return floored.toInstant();
    }

    public synchronized void applyEvent(String code, Instant ts) {
        Instant key = floorToBucket(ts);
        KpiBucket bucket = buckets.stream()
                .filter(b -> b.getBucketStart().equals(key))
                .findFirst()
                .orElseGet(() -> {
                    KpiBucket nb = new KpiBucket(key);
                    buckets.addLast(nb);
                    // 오래된 것 제거
                    while (buckets.size() > MAX_BUCKETS) buckets.pollFirst();
                    return nb;
                });
        bucket.inc(code);
    }

    public synchronized List<Map<String, Object>> getBars() {
        List<Map<String, Object>> out = new ArrayList<>();
        for (KpiBucket b : buckets) {
            int a0 = b.getA0(), a1 = b.getA1(), b0 = b.getB0(), b1 = b.getB1();
            int total = a0 + a1 + b0 + b1;
            int def = a1 + b1;
            Map<String, Object> row = new LinkedHashMap<>();
            row.put("bucketTime", b.getBucketStart().toString());
            // 그래프 계산에 사용할 필드(프론트에서 그대로 씀)
            row.put("a0", a0); row.put("a1", a1);
            row.put("b0", b0); row.put("b1", b1);
            row.put("totalInductorCount", total);
            row.put("lowDefectiveInductorCount", b1);   // B 라인 불량
            row.put("highDefectiveInductorCount", a1);  // A 라인 불량
            row.put("highInductorCount", a0 + a1);      // A 라인 전체
            row.put("lowInductorCount",  b0 + b1);      // B 라인 전체
            out.add(row);
        }
        return out;
    }

    public synchronized KpiDto snapshotTotal() {
        int a0=0,a1=0,b0=0,b1=0;
        for (KpiBucket b : buckets) {
            a0 += b.getA0(); a1 += b.getA1();
            b0 += b.getB0(); b1 += b.getB1();
        }
        return KpiDto.builder()
                .a0(a0).a1(a1).b0(b0).b1(b1)
                .ts(Instant.now().toEpochMilli())
                .build();
    }
}
