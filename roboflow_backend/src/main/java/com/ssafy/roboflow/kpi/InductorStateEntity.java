package com.ssafy.roboflow.kpi;

import jakarta.persistence.*;
import lombok.*;

import java.time.LocalDate;
import java.time.LocalDateTime;

@Entity
@Table(name = "inductor_states")
@Getter @NoArgsConstructor @AllArgsConstructor @Builder
public class InductorStateEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "`date`", nullable = false)
    private LocalDate date;

    @Column(name = "bucket_time")
    private LocalDateTime bucketTime;

    @Column(name = "total_inductor_count", nullable = false)
    private Integer totalInductorCount;

    @Column(name = "low_inductor_count", nullable = false)
    private Integer lowInductorCount;

    @Column(name = "high_inductor_count", nullable = false)
    private Integer highInductorCount;

    @Column(name = "low_defective_inductor_count", nullable = false)
    private Integer lowDefectiveInductorCount;

    @Column(name = "high_defective_inductor_count", nullable = false)
    private Integer highDefectiveInductorCount;
}
