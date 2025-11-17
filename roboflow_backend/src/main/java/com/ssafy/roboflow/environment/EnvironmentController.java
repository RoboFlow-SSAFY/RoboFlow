// src/main/java/com/ssafy/roboflow/environment/EnvironmentController.java
package com.ssafy.roboflow.environment;

import lombok.RequiredArgsConstructor;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/environment")
@RequiredArgsConstructor
public class EnvironmentController {

    private final EnvironmentState state;

    @GetMapping
    public ResponseEntity<Map<String, Object>> getEnvironmentData() {
        return ResponseEntity.ok(
                Map.of(
                        "temperatureC", state.getTemperatureC(),
                        "humidityPct", state.getHumidityPct()
                )
        );
    }
}
