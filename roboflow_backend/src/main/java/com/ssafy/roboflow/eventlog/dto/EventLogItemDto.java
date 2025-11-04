package com.ssafy.roboflow.eventlog.dto;

import lombok.AllArgsConstructor;
import lombok.Getter;
import java.time.OffsetDateTime;

@Getter
@AllArgsConstructor
public class EventLogItemDto {
    // 응답 스펙에 맞춰 snake_case 필드명
    private OffsetDateTime created_at;
    private String event_content;
    private String event_location;
    private String product_name;
    private String module_name;
}
