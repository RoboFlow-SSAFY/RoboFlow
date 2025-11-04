// src/main/java/com/ssafy/roboflow/eventlog/EventlogController.java
package com.ssafy.roboflow.eventlog.controller;

import com.ssafy.roboflow.eventlog.dto.*;
import com.ssafy.roboflow.eventlog.service.EventlogService;
import lombok.RequiredArgsConstructor;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.*;

import java.time.OffsetDateTime;

@RestController
@RequestMapping("/api/eventlog")
@RequiredArgsConstructor
public class EventlogController {

    private final EventlogService service;

    @GetMapping
    public PageResponse<EventLogItemDto> getEventLogs(
            @RequestParam(value = "from", required = false)
            @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME)
            OffsetDateTime from,

            @RequestParam(value = "to", required = false)
            @DateTimeFormat(iso = DateTimeFormat.ISO.DATE_TIME)
            OffsetDateTime to,

            @RequestParam(value = "module", required = false) String module,
            @RequestParam(value = "location", required = false) String location,

            @RequestParam(value = "page", defaultValue = "0") int page,
            @RequestParam(value = "size", defaultValue = "20") int size
    ) {
        return service.search(from, to, module, location, page, size);
    }
}
