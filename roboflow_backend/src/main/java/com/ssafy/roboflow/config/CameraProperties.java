package com.ssafy.roboflow.config;

import jakarta.annotation.PostConstruct;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

import java.util.Map;

@Slf4j
@Component
@ConfigurationProperties(prefix = "cameras")
public class CameraProperties {

    private Map<String, String> map;

    @PostConstruct
    public void init() {
        if (map == null || map.isEmpty()) {
            log.error("Camera properties are not loaded properly.");
        } else {
            log.info("Camera properties loaded successfully.");
        }
    }

    public String urlOf(String name) {
        if (map == null || map.isEmpty()) {
            log.error("Camera map is null or empty.");
            return null;
        }

        String url = map.get(name);
        if (url == null) {
            log.warn("No URL found for camera: {}", name);
            return null; // 카메라가 없을 경우 null 반환
        }
        return url;
    }
}