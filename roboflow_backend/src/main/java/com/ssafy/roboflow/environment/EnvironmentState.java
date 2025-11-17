// src/main/java/com/ssafy/roboflow/environment/EnvironmentState.java
package com.ssafy.roboflow.environment;

import lombok.Getter;
import lombok.Setter;
import org.springframework.stereotype.Component;

@Getter
@Setter
@Component
public class EnvironmentState {
    private Double temperatureC = 0.0;
    private Double humidityPct = 0.0;
}
