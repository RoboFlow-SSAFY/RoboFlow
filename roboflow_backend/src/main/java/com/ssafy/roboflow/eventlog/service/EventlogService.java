// src/main/java/com/ssafy/roboflow/eventlog/EventlogService.java
package com.ssafy.roboflow.eventlog.service;

import com.ssafy.roboflow.eventlog.dto.EventLogItemDto;
import com.ssafy.roboflow.eventlog.dto.PageResponse;
import com.ssafy.roboflow.eventlog.entity.EventlogEntity;
import com.ssafy.roboflow.eventlog.repository.EventlogRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.*;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.stereotype.Service;

import java.time.OffsetDateTime;
import java.util.List;

@Service
@RequiredArgsConstructor
public class EventlogService {

    private final EventlogRepository repository;

    public PageResponse<EventLogItemDto> search(
            OffsetDateTime from,
            OffsetDateTime to,
            String module,
            String location,
            int page,
            int size
    ) {
        Specification<EventlogEntity> spec = (root, q, cb) -> cb.conjunction();

        if (from != null) {
            spec = spec.and((root, q, cb) -> cb.greaterThanOrEqualTo(root.get("createdAt"), from));
        }
        if (to != null) {
            spec = spec.and((root, q, cb) -> cb.lessThanOrEqualTo(root.get("createdAt"), to));
        }
        if (module != null && !module.isBlank()) {
            spec = spec.and((root, q, cb) -> cb.equal(root.get("moduleName"), module));
        }
        if (location != null && !location.isBlank()) {
            spec = spec.and((root, q, cb) -> cb.equal(root.get("eventLocation"), location));
        }

        Pageable pageable = PageRequest.of(page, size, Sort.by(Sort.Direction.DESC, "createdAt"));
        Page<EventlogEntity> result = repository.findAll(spec, pageable);

        List<EventLogItemDto> content = result.getContent().stream()
                .map(e -> new EventLogItemDto(
                        e.getCreatedAt(),
                        e.getEventContent(),
                        e.getEventLocation(),
                        e.getProductName(),
                        e.getModuleName()
                ))
                .toList();

        return new PageResponse<>(
                content,
                result.getNumber(),
                result.getSize(),
                result.getTotalElements(),
                result.getTotalPages()
        );
    }
}
