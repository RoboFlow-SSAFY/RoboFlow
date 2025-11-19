// src/main/java/com/ssafy/roboflow/kpi/KpiService.java
package com.ssafy.roboflow.kpi;

import com.ssafy.roboflow.eventlog.EventLogInputDto;
import com.ssafy.roboflow.eventlog.EventlogService;
import lombok.RequiredArgsConstructor;
import org.springframework.messaging.simp.SimpMessagingTemplate;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;

@Service
@RequiredArgsConstructor
public class KpiService {

    private static final long KPI_ROW_ID = 1L;

    private final KpiRepository kpiRepository;
    private final SimpMessagingTemplate messagingTemplate;
    private final EventlogService eventlogService;

    @Transactional
    public void applyEvent(String code, Instant ts) {
        if (code == null || code.isBlank()) return;

        String normalized = code.trim().toUpperCase();
        if (ts == null) ts = Instant.now();

        // 1) DB에서 한 줄 로드 (없으면 새로 생성)
        KpiEntity kpi = kpiRepository.findById(KPI_ROW_ID)
                .orElseGet(() -> KpiEntity.builder()
                        .id(KPI_ROW_ID)
                        .a0(0).a1(0).b0(0).b1(0)
                        .lastEventTs(null)  // null로 초기화
                        .build()
                );

        // 2) 코드에 따라 카운트 +1
        switch (normalized) {
            case "A0" -> kpi.setA0(kpi.getA0() + 1);
            case "A1" -> kpi.setA1(kpi.getA1() + 1);
            case "B0" -> kpi.setB0(kpi.getB0() + 1);
            case "B1" -> kpi.setB1(kpi.getB1() + 1);
            default -> { return; } // 잘못된 코드면 무시
        }

        kpi.setLastEventTs(ts);  // 마지막 이벤트 타임스탬프 업데이트
        kpiRepository.save(kpi);   // 💾 H2에 저장

        // 3) 요약 DTO 만들어서 STOMP로 KPI 전송
        KpiSummaryDto summary = toSummary(kpi);
        messagingTemplate.convertAndSend("/topic/kpi-summary", summary);

        // 4) EventLog에 같은 이벤트 기록
        EventLogInputDto logDto = buildEventLogDto(normalized);
        eventlogService.append(logDto);  // DB 저장 + /topic/eventlog push
    }

    @Transactional(readOnly = true)
    public KpiSummaryDto snapshotSummary() {
        KpiEntity kpi = kpiRepository.findById(KPI_ROW_ID)
                .orElseGet(() -> KpiEntity.builder()
                        .id(KPI_ROW_ID)
                        .a0(0).a1(0).b0(0).b1(0)
                        .lastEventTs(null)  // null로 초기화
                        .build()
                );
        return toSummary(kpi);
    }

    // --- isHealthy 메서드 추가 ---
    /**
     * KPI 시스템의 상태를 체크하는 메서드
     *
     * @param timeoutSeconds 최근 몇 초 이내에 이벤트가 발생했는지 확인
     * @return true: 최근 timeoutSeconds 이내에 이벤트 발생 / false: 그렇지 않음
     */
    public synchronized boolean isHealthy(long timeoutSeconds) {
        // 마지막 이벤트 타임스탬프가 없다면 비정상
        KpiEntity kpi = kpiRepository.findById(KPI_ROW_ID)
                .orElse(null);
        if (kpi == null || kpi.getLastEventTs() == null) {
            return false;
        }

        Instant threshold = Instant.now().minusSeconds(timeoutSeconds);
        return kpi.getLastEventTs().isAfter(threshold);  // 마지막 이벤트가 threshold 이후이면 정상
    }

    // --- 내부 변환 로직들 ---
    private KpiSummaryDto toSummary(KpiEntity k) {
        long lineA = k.getA0() + k.getA1();
        long lineB = k.getB0() + k.getB1();
        long defective = k.getA1() + k.getB1();
        long total = lineA + lineB;

        return KpiSummaryDto.builder()
                .total((int) total)
                .lineA((int) lineA)
                .lineB((int) lineB)
                .defective((int) defective)
                .build();
    }

    private EventLogInputDto buildEventLogDto(String normalizedCode) {
        String location;
        String productName;
        boolean defective;

        if (normalizedCode.startsWith("A")) {
            location = "AGV 01";
            productName = "1번 제품";
        } else {
            location = "AGV 02";
            productName = "2번 제품";
        }

        defective = normalizedCode.endsWith("1");
        String content = defective ? "불량 인덕터 감지" : "정상 처리";

        return EventLogInputDto.builder()
                .event_content(content)
                .event_location(location)
                .product_name(productName)
                .module_name("KPI")
                .build();
    }
}
