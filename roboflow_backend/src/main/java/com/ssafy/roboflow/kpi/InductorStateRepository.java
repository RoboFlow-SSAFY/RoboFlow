package com.ssafy.roboflow.kpi;

import org.springframework.stereotype.Repository;
import org.springframework.data.jpa.repository.JpaRepository;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Optional;

@Repository
public interface InductorStateRepository extends JpaRepository<InductorStateEntity, Long> {

    List<InductorStateEntity> findByBucketTimeBetweenOrderByBucketTimeAsc(
            LocalDateTime start, LocalDateTime end
    );
}