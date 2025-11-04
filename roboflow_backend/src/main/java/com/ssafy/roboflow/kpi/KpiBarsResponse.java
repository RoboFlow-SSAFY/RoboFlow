package com.ssafy.roboflow.kpi;

import lombok.AllArgsConstructor;
import lombok.Getter;

@Getter
@AllArgsConstructor
public class KpiBarsResponse {
    private String bucket; // "30m"
    private int size;      // 5
    private java.util.List<KpiDto> bars;
}