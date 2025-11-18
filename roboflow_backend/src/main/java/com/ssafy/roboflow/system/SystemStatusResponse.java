// src/main/java/com/ssafy/roboflow/system/SystemStatusResponse.java
package com.ssafy.roboflow.system;

import lombok.AllArgsConstructor;
import lombok.Getter;

@Getter
@AllArgsConstructor
public class SystemStatusResponse {

    private boolean environment;
    private boolean eventlog;
    private boolean kpi;
    private boolean cameraAgv1;
    private boolean cameraAgv2;
    private boolean cameraConveyor;
}
