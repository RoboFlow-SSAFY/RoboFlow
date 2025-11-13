package com.ssafy.roboflow.camera;

import lombok.extern.slf4j.Slf4j;
import com.ssafy.roboflow.config.CameraProperties;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.io.*;
import java.net.HttpURLConnection;
import java.net.URI;
import java.util.logging.Logger;

@Slf4j
@RestController
@RequestMapping("/api/cam")
@RequiredArgsConstructor
public class CameraController {

    private final CameraProperties props;

    @GetMapping(value = "/{name}", produces = "multipart/x-mixed-replace; boundary=frame")
    public void proxy(@PathVariable String name, HttpServletResponse resp) throws IOException {
        String target = props.urlOf(name);
        if (target == null) {
            // 카메라가 없을 경우 404 응답
            resp.sendError(HttpStatus.NOT_FOUND.value(), "Camera not found: " + name);
            return;
        }

        resp.setStatus(HttpStatus.OK.value());
        resp.setContentType("multipart/x-mixed-replace; boundary=frame");
        resp.setHeader("Cache-Control", "no-cache, no-store, must-revalidate");
        resp.setHeader("Pragma", "no-cache");

        URI uri = URI.create(target);
        HttpURLConnection con = (HttpURLConnection) uri.toURL().openConnection();
        con.setConnectTimeout(5000);  // 연결 시간 초과 설정
        con.setReadTimeout(0);  // 무한 대기 (데이터 스트리밍)
        con.setRequestProperty("Connection", "Keep-Alive");

        try (InputStream in = con.getInputStream();
             OutputStream out = resp.getOutputStream()) {
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) != -1) {
                out.write(buf, 0, n);
                out.flush();
            }
        } catch (IOException e) {
            log.error("Error while streaming camera feed: " + e.getMessage());
            resp.sendError(HttpStatus.INTERNAL_SERVER_ERROR.value(), "Error streaming camera feed.");
        } finally {
            con.disconnect();
        }
    }

    @GetMapping("/{name}/health")
    public String health(@PathVariable String name) {
        String cameraUrl = props.urlOf(name);
        // 카메라 URL이 없는 경우 "카메라 없음" 메시지 반환
        return cameraUrl != null ? "OK" : "Camera not found: " + name;
    }
}