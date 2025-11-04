package com.ssafy.roboflow.eventlog.repository;

import com.ssafy.roboflow.eventlog.entity.EventlogEntity;
import org.springframework.data.jpa.repository.*;
import org.springframework.stereotype.Repository;

@Repository
public interface EventlogRepository extends JpaRepository<EventlogEntity, Long>,
        JpaSpecificationExecutor<EventlogEntity> {
}
