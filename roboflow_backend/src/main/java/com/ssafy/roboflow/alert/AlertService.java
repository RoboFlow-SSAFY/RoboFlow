package com.ssafy.roboflow.alert;

import org.springframework.stereotype.Service;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

import java.io.IOException;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.*;

@Service
public class AlertService {
    private final List<SseEmitter> emitters = new CopyOnWriteArrayList<>();
    private final Deque<Alert> last = new LinkedList<>();
    private static final int MAX_HISTORY = 100;

    public SseEmitter subscribe() {
        SseEmitter emitter = new SseEmitter(0L); // 무제한
        emitters.add(emitter);
        emitter.onTimeout(() -> emitters.remove(emitter));
        emitter.onCompletion(() -> emitters.remove(emitter));
        return emitter;
    }

    public synchronized void publish(Alert a) {
        // 히스토리 보관
        last.addLast(a);
        while (last.size() > MAX_HISTORY) last.removeFirst();

        // 구독자에게 전송
        List<SseEmitter> dead = new ArrayList<>();
        for (SseEmitter e : emitters) {
            try {
                e.send(SseEmitter.event()
                        .name("alert")
                        .id(a.getId())
                        .data(a));
            } catch (IOException ex) {
                dead.add(e);
            }
        }
        emitters.removeAll(dead);
    }

    public List<Alert> history() {
        return new ArrayList<>(last);
    }

    // 개발용 목업
    public void mock(String level, String msg, String src) {
        publish(Alert.builder()
                .id(UUID.randomUUID().toString())
                .level(level)
                .message(msg)
                .source(src)
                .at(Instant.now())
                .build());
    }
}
