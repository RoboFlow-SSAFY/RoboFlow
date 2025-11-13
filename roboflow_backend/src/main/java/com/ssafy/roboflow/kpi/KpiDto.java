package com.ssafy.roboflow.kpi;

import lombok.*;

import java.time.LocalDate;

@Getter @Setter @NoArgsConstructor
@AllArgsConstructor @Builder
public class KpiDto {
    private int a0; // 정상(코일 적게 감김 라인)
    private int a1; // 비정상(코일 적게 감김 라인)
    private int b0; // 정상(코일 많이 감김 라인)
    private int b1; // 비정상(코일 많이 감김 라인)
    private Long ts;
}