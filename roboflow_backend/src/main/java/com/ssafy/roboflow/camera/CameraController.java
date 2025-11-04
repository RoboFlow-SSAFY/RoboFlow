package com.ssafy.roboflow.camera;

import com.ssafy.roboflow.config.CameraProperties;
import jakarta.servlet.http.HttpServletResponse;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;

import java.io.*;
import java.net.HttpURLConnection;
import java.net.URI;
import java.net.URL;

@RestController
@RequestMapping("/api/cam")
@RequiredArgsConstructor
public class CameraController {

    private final CameraProperties props;

    @GetMapping(value = "/{name}", produces = "multipart/x-mixed-replace; boundary=frame")
    public void proxy(@PathVariable String name, HttpServletResponse resp) throws IOException {
        String target = props.urlOf(name);
        if (target == null) {
            resp.sendError(HttpStatus.NOT_FOUND.value(), "Unknown camera: " + name);
            return;
        }

        resp.setStatus(HttpStatus.OK.value());
        resp.setContentType("multipart/x-mixed-replace; boundary=frame");
        resp.setHeader("Cache-Control", "no-cache, no-store, must-revalidate");
        resp.setHeader("Pragma", "no-cache");

        URI uri = URI.create(target);
        HttpURLConnection con = (HttpURLConnection) uri.toURL().openConnection();
        con.setConnectTimeout(5000);
        con.setReadTimeout(0);
        con.setRequestProperty("Connection", "Keep-Alive");

        try (InputStream in = con.getInputStream();
             OutputStream out = resp.getOutputStream()) {
            byte[] buf = new byte[8192];
            int n;
            while ((n = in.read(buf)) != -1) {
                out.write(buf, 0, n);
                out.flush();
            }
        } catch (IOException ignore) {
        } finally {
            con.disconnect();
        }
    }

    // 선택: 상태 확인용
    @GetMapping("/{name}/health")
    public String health(@PathVariable String name) {
        return props.urlOf(name) != null ? "OK" : "UNKNOWN";
    }
}
