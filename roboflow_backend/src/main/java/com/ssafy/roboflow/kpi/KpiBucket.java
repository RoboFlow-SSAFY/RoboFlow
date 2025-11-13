// com/ssafy/roboflow/kpi/KpiBucket.java
package com.ssafy.roboflow.kpi;

import lombok.Getter;

import java.time.Instant;

@Getter
public class KpiBucket {
    private final Instant bucketStart; // 버킷 시작(분 단위 내림)
    private int a0, a1, b0, b1;

    public KpiBucket(Instant bucketStart) {
        this.bucketStart = bucketStart;
    }
    public void inc(String code) {
        switch (code) {
            case "A0" -> a0++;
            case "A1" -> a1++;
            case "B0" -> b0++;
            case "B1" -> b1++;
            default -> {}
        }
    }
}
