// src/main/java/com/ssafy/roboflow/kpi/KpiDto.java
package com.ssafy.roboflow.kpi;

import lombok.*;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class KpiDto {

    // A 라인 정상 / 불량
    private int a0; // 정상(코일 적게 감김 라인)
    private int a1; // 비정상(코일 적게 감김 라인)

    // B 라인 정상 / 불량
    private int b0; // 정상(코일 많이 감김 라인)
    private int b1; // 비정상(코일 많이 감김 라인)

    // 마지막 이벤트 시각 (epoch millis)
    private Long ts;
}
