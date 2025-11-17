// src/main/java/com/ssafy/roboflow/eventlog/EventLogInputDto.java
package com.ssafy.roboflow.eventlog;

import lombok.Getter;
import lombok.NoArgsConstructor;

@Getter
@NoArgsConstructor
public class EventLogInputDto {

    // 라즈베리파이에서 보내는 JSON 키:
    //  { "event_content": "...", "event_location": "...", "product_name": "...", "module_name": "..." }

    private String event_content;
    private String event_location;
    private String product_name;
    private String module_name;
}
