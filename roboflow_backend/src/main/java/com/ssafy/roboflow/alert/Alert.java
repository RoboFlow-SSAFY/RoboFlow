package com.ssafy.roboflow.alert;

import lombok.*;
import java.time.Instant;

@Getter @Setter @NoArgsConstructor @AllArgsConstructor @Builder
public class Alert {
    private String id;        // UUID
    private String level;     // INFO | WARN | ERROR | RECOVERY
    private String message;   // "카메라 영상 입력 끊김"
    private String source;    // agv1 | agv2 | conveyor | system ...
    private Instant at;       // 발생 시각
}