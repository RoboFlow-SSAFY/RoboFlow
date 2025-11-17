// CamSignalController.java
package com.ssafy.roboflow.camera;

import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.web.client.RestTemplateBuilder;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestTemplate;

@RestController
@RequestMapping("/api/cam")
@CrossOrigin(origins = "http://localhost:3000")
@Slf4j
public class CameraController {

    private final RestTemplate restTemplate;

    @Value("${cameras.agv1}")
    private String agv1OfferUrl;

    public CameraController(RestTemplateBuilder builder) {
        this.restTemplate = builder.build();
    }

    @PostMapping("/agv1/offer")
    public ResponseEntity<String> proxyOffer(@RequestBody String body) {
        try {
            log.info("AGV1 offer 전달 시작: url={}, body={}", agv1OfferUrl, body);

            HttpHeaders headers = new HttpHeaders();
            headers.setContentType(MediaType.APPLICATION_JSON);
            HttpEntity<String> entity = new HttpEntity<>(body, headers);

            ResponseEntity<String> piResponse =
                    restTemplate.postForEntity(agv1OfferUrl, entity, String.class);

            log.info("Pi 응답 status={}, body={}", piResponse.getStatusCode(), piResponse.getBody());

            return ResponseEntity
                    .status(piResponse.getStatusCode())
                    .body(piResponse.getBody());

        } catch (Exception e) {
            log.error("Pi offer 호출 실패: url=" + agv1OfferUrl, e);
            return ResponseEntity
                    .status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body("Pi call error: " + e.getClass().getSimpleName() + " - " + e.getMessage());
        }
    }
}
