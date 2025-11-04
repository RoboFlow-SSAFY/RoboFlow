package com.ssafy.roboflow.kpi;

import lombok.AllArgsConstructor;
import lombok.Getter;

import java.time.LocalDate;

@Getter @AllArgsConstructor
public class KpiDto {
    private java.time.LocalDateTime bucket_time;
    private Integer total_inductor_count;
    private Integer low_inductor_count;
    private Integer high_inductor_count;
    private Integer low_defective_inductor_count;
    private Integer high_defective_inductor_count;
}