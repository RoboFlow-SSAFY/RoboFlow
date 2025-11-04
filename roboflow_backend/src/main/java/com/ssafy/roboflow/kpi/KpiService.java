package com.ssafy.roboflow.kpi;

import com.ssafy.roboflow.kpi.InductorStateRepository;
import com.ssafy.roboflow.kpi.KpiBarsResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.*;
import java.util.*;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class KpiService {

    private final InductorStateRepository repo;
    private static final int BUCKET_MINUTES = 30;
    private static final int FIXED_N = 5;
    private static final ZoneId ZONE = ZoneId.of("Asia/Seoul");

    /** 최근 30분 단위 5개 고정 */
    public KpiBarsResponse last5Bars() {
        LocalDateTime now = LocalDateTime.now(ZONE);
        LocalDateTime endBucket = truncateTo30m(now); // 13:17 -> 13:00
        LocalDateTime startBucket = endBucket.minusMinutes((long) BUCKET_MINUTES * (FIXED_N - 1));

        var rows = repo.findByBucketTimeBetweenOrderByBucketTimeAsc(startBucket, endBucket);

        Map<LocalDateTime, InductorStateEntity> map = rows.stream()
                .collect(Collectors.toMap(InductorStateEntity::getBucketTime, x -> x, (a,b)->a));

        List<KpiDto> bars = new ArrayList<>(FIXED_N);
        LocalDateTime t = startBucket;
        for (int i = 0; i < FIXED_N; i++, t = t.plusMinutes(BUCKET_MINUTES)) {
            InductorStateEntity r = map.get(t);
            if (r == null) {
                bars.add(new KpiDto(t, 0, 0, 0, 0, 0));
            } else {
                bars.add(new KpiDto(
                        r.getBucketTime(),
                        r.getTotalInductorCount(),
                        r.getLowInductorCount(),
                        r.getHighInductorCount(),
                        r.getLowDefectiveInductorCount(),
                        r.getHighDefectiveInductorCount()
                ));
            }
        }
        return new KpiBarsResponse("30m", FIXED_N, bars);
    }

    private static LocalDateTime truncateTo30m(LocalDateTime dt) {
        int m = dt.getMinute();
        int bucketMinute = (m < 30) ? 0 : 30;
        return dt.withMinute(bucketMinute).withSecond(0).withNano(0);
    }
}
