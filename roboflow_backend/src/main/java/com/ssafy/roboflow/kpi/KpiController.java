// src/main/java/com/ssafy/roboflow/kpi/KpiController.java
package com.ssafy.roboflow.kpi;

import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.Instant;

@RestController
@RequestMapping("/api/kpi")
@RequiredArgsConstructor
public class KpiController {

    private final KpiService service;

    /**
     * AI 서버가 호출하는 엔드포인트
     *
     * POST /api/kpi/event
     * Body 예시: { "code": "A0" }  또는 { "code": "B1", "ts": 1731460000000 }
     *
     * 응답: 현재까지 누적된 전체 KPI (KpiDto)
     */
    @PostMapping("/event")
    public ResponseEntity<KpiDto> pushEvent(@RequestBody KpiEventDto dto) {
        String code = dto.getCode();
        if (code == null || code.isBlank()) {
            return ResponseEntity.badRequest().build();
        }

        Instant ts = (dto.getTs() != null)
                ? Instant.ofEpochMilli(dto.getTs())
                : Instant.now();

        service.applyEvent(code, ts);

        // 현 시점까지의 누적 합계를 같이 돌려줌 (원하면 204로 바꿀 수도 있음)
        return ResponseEntity.ok(service.snapshotTotal());
    }

    /**
     * 대시보드에서 KPI 요약 조회할 때 사용
     *
     * GET /api/kpi/summary
     */
    @GetMapping("/summary")
    public KpiDto summary() {
        return service.snapshotTotal();
    }
}
