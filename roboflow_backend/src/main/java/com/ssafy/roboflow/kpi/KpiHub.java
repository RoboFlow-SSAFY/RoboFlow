// com/ssafy/roboflow/kpi/KpiHub.java
package com.ssafy.roboflow.kpi;

import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;
import java.io.IOException;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

@Component
public class KpiHub {
    private final List<SseEmitter> emitters = new CopyOnWriteArrayList<>();

    public SseEmitter subscribe() {
        SseEmitter e = new SseEmitter(30L * 60 * 1000);
        emitters.add(e);
        e.onError(ex -> emitters.remove(e));
        e.onTimeout(() -> emitters.remove(e));
        e.onCompletion(() -> emitters.remove(e));
        sendSafe(e, "ping", "ok");
        return e;
    }

    public void broadcast(KpiDto dto) {
        for (SseEmitter e : emitters) sendSafe(e, "kpi", dto);
    }

    private void sendSafe(SseEmitter e, String name, Object data) {
        try { e.send(SseEmitter.event().name(name).data(data)); }
        catch (IOException ex) { emitters.remove(e); try { e.complete(); } catch (Exception ignored) {} }
    }
}
