// com/ssafy/roboflow/kpi/KpiController.java
package com.ssafy.roboflow.kpi;

import lombok.RequiredArgsConstructor;
import org.springframework.http.MediaType;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

import java.time.Instant;

@RestController
@RequestMapping("/api/kpi")
@RequiredArgsConstructor
public class KpiController {
    private final KpiService service;
    private final KpiHub hub;

    // AI 서버가 단건 이벤트 푸시: { "code": "A0", "ts": 1731460000000? }
    @PostMapping("/event")
    public void pushEvent(@RequestBody KpiEventDto dto) {
        String code = dto.getCode();
        if (code == null) return;
        Instant ts = dto.getTs() != null ? Instant.ofEpochMilli(dto.getTs()) : Instant.now();
        service.applyEvent(code, ts);
        hub.broadcast(service.snapshotTotal()); // 합계 스냅샷을 실시간 브로드캐스트
    }

    // 초기 막대 그래프 데이터
    @GetMapping("/bars")
    public Object bars() {
        return java.util.Map.of("bars", service.getBars());
    }

    // SSE 구독 (프론트)
    @GetMapping(value = "/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    public SseEmitter stream() {
        return hub.subscribe();
    }
}
