package com.ssafy.roboflow.environment;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.HashMap;
import java.util.Map;

@RestController
@RequestMapping("/api/environment")
public class EnvironmentController {

    @GetMapping
    public ResponseEntity<Map<String, String>> getEnvironmentData() {
        Map<String, String> data = new HashMap<>();
        // 예시 데이터, 실제 센서 데이터로 교체
        data.put("temperature", "24°C");
        data.put("humidity", "50%");
        return ResponseEntity.ok(data);
    }
}
