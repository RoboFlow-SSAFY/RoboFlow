// src/main/java/com/ssafy/roboflow/kpi/KpiController.java
package com.ssafy.roboflow.kpi;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.time.Instant;

@RestController
@RequestMapping("/api/kpi")
@RequiredArgsConstructor
@Slf4j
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
    public ResponseEntity<Void> pushEvent(@RequestBody KpiEventDto dto) {
        log.info("[KPI] /api/kpi/event 요청 수신: dto={}", dto);

        if (dto == null) {
            log.warn("[KPI] 요청 바디가 null 입니다.");
            return ResponseEntity.badRequest().build();
        }

        String code = dto.getCode();
        if (code == null || code.isBlank()) {
            log.warn("[KPI] code 값이 비어있습니다. dto={}", dto);
            return ResponseEntity.badRequest().build();
        }

        Instant ts = (dto.getTs() != null)
                ? Instant.ofEpochMilli(dto.getTs())
                : Instant.now();

        log.info("[KPI] 컨트롤러에서 파라미터 파싱 완료: code={}, ts(ms)={}", code, ts.toEpochMilli());

        // 실제 서비스 로직 호출 (원하면 잠깐 주석 처리해도 됨)
        service.applyEvent(code, ts);
        log.info("[KPI] service.applyEvent 호출 완료");

        // AI 서버는 200 OK 만 받으면 "전송 성공"이라고 보면 됨
        return ResponseEntity.ok().build();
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
