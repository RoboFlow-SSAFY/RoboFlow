// src/main/java/com/ssafy/roboflow/kpi/KpiBucket.java
package com.ssafy.roboflow.kpi;

import lombok.Getter;

import java.time.Instant;

@Getter
public class KpiBucket {

    // 이 버킷이 대표하는 시작 시각(분 단위 내림)
    private final Instant bucketStart;

    private int a0, a1, b0, b1;

    public KpiBucket(Instant bucketStart) {
        this.bucketStart = bucketStart;
    }

    public void inc(String code) {
        if (code == null) return;

        switch (code) {
            case "A0" -> a0++;
            case "A1" -> a1++;
            case "B0" -> b0++;
            case "B1" -> b1++;
            default -> {
                // 모르는 코드는 무시
            }
        }
    }
}
