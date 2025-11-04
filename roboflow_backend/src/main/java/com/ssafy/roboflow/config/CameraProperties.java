package com.ssafy.roboflow.config;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.stereotype.Component;

import java.util.Map;

@Component
@ConfigurationProperties(prefix = "cameras")
public class CameraProperties {
    private Map<String, String> map;
    public Map<String, String> getMap() { return map; }
    public void setMap(Map<String, String> map) { this.map = map; }
    public String urlOf(String name) { return map != null ? map.get(name) : null; }
}