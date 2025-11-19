// src/main/java/com/ssafy/roboflow/kpi/KpiSummaryDto.java
package com.ssafy.roboflow.kpi;

import lombok.*;

@Getter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class KpiSummaryDto {

    private int total;     // 총 처리량 = (A0+A1) + (B0+B1)
    private int lineA;     // 1번 제품 = A 라인 전체
    private int lineB;     // 2번 제품 = B 라인 전체
    private int defective; // 불량 = A1 + B1
}
