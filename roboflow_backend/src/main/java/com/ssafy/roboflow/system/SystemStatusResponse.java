// src/main/java/com/ssafy/roboflow/system/SystemStatusResponse.java
package com.ssafy.roboflow.system;

import lombok.AllArgsConstructor;
import lombok.Getter;

@Getter
@AllArgsConstructor
public class SystemStatusResponse {

    // "UP" / "DOWN" / "WARN" 같은 문자열로 줄 거야
    private String visionModel;
    private String camera;
    private String ir1;
    private String ir2;
    private String ir3;
    private String motor1;
    private String motor2;
    private String motor3;
}
