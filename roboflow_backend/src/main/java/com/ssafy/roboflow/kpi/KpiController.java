package com.ssafy.roboflow.kpi;

import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.*;

import java.time.ZoneId;

@RestController
@RequestMapping("/api/kpi")
@RequiredArgsConstructor
public class KpiController {

    private final KpiService kpiService;

    @GetMapping("/bars")
    public KpiBarsResponse getBars() {
        return kpiService.last5Bars();
    }
}
