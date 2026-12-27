package com.linkforge.analytics;

import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;

@RestController
@CrossOrigin(origins = "${FRONTEND_ORIGIN:http://localhost:5173}")
@RequestMapping
public class AnalyticsController {
    private final RestClient api;

    public AnalyticsController(@Value("${api.base-url}") String apiBaseUrl) {
        this.api = RestClient.builder().baseUrl(apiBaseUrl).build();
    }

    @GetMapping("/health")
    public Map<String, String> health() {
        return Map.of("status", "ok", "service", "java-analytics");
    }

    @GetMapping("/stats")
    public Map<?, ?> stats() {
        return api.get().uri("/api/stats").retrieve().body(Map.class);
    }

    @GetMapping("/stats/{code}")
    public Map<?, ?> statsForCode(@PathVariable String code) {
        return api.get().uri("/api/analytics/{code}", code).retrieve().body(Map.class);
    }

    @PostMapping("/events/click")
    public ResponseEntity<?> recordClick(@RequestBody ClickRequest request) {
        Map<?, ?> result = api.post().uri("/api/events/click")
            .contentType(MediaType.APPLICATION_JSON)
            .body(request)
            .retrieve().body(Map.class);
        return ResponseEntity.accepted().body(result);
    }

    public record ClickRequest(String code, String user_agent) {}
}
