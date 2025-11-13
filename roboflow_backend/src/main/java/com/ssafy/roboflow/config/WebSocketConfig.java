package com.ssafy.roboflow.config;

import org.springframework.context.annotation.Configuration;
import org.springframework.messaging.simp.config.MessageBrokerRegistry;
import org.springframework.web.socket.config.annotation.*;

@Configuration
@EnableWebSocketMessageBroker
public class WebSocketConfig implements WebSocketMessageBrokerConfigurer {

    @Override
    public void registerStompEndpoints(StompEndpointRegistry registry) {
        registry.addEndpoint("/ws")                 // 브라우저/외부 클라이언트 접속 엔드포인트
                .setAllowedOriginPatterns("*")     // 필요 시 도메인으로 제한
                .withSockJS();                     // 선택: SockJS 사용
    }

    @Override
    public void configureMessageBroker(MessageBrokerRegistry registry) {
        registry.setApplicationDestinationPrefixes("/app"); // 수신(@MessageMapping)
        registry.enableSimpleBroker("/topic");              // 송신 브로커(구독 경로)
    }
}
