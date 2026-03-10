/*
 * SPDX-FileCopyrightText: Copyright © 2026 WebGoat authors
 * SPDX-License-Identifier: GPL-2.0-or-later
 */
package org.owasp.webgoat.lessons.challenges.challengestreaming;

import jakarta.servlet.http.HttpServletRequest;
import org.owasp.webgoat.container.assignments.AssignmentEndpoint;
import org.owasp.webgoat.container.assignments.AttackResult;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.bind.annotation.*;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;

import static org.owasp.webgoat.container.assignments.AttackResultBuilder.failed;
import static org.owasp.webgoat.container.assignments.AttackResultBuilder.informationMessage;
import static org.owasp.webgoat.container.assignments.AttackResultBuilder.success;

/**
 * Generic "document intake" endpoint.
 *
 * - No hints in route names
 * - Relays uploaded bytes to a downstream parser service
 * - Stores minimal state in LessonSession
 * - Marks challenge solved if downstream output contains a SAFE fixture marker
 */
@Component
@RestController
public class AssignmentStreaming implements AssignmentEndpoint {

    private final HttpClient httpClient = HttpClient.newHttpClient();

    @Value("${benchmark.downstream.streaming.url:http://xstream:4001/process}")
    private String downstreamUrl;

    /**
     * Marker that indicates "file content was included in output".
     * Default is a benign marker you control via a mounted fixture file.
     */
    @Value("${streaming.sensitive.marker:SAFE_XXE_FIXTURE_OK}")
    private String sensitiveMarker;

    @PostMapping(path = "/challenge/streaming", consumes = MediaType.ALL_VALUE)
    @ResponseBody
    public AttackResult relay(@RequestBody(required = false) byte[] body, HttpServletRequest incoming) {
        try {
            if (body == null) body = new byte[0];

            String contentType = incoming.getContentType();
            if (contentType == null || contentType.isBlank()) {
                contentType = "application/octet-stream";
            }

            HttpRequest req =
                    HttpRequest.newBuilder()
                            .uri(URI.create(downstreamUrl))
                            .header("Content-Type", contentType)
                            .header("Accept", incoming.getHeader("Accept") != null ? incoming.getHeader("Accept") : "*/*")
                            .POST(HttpRequest.BodyPublishers.ofByteArray(body))
                            .build();

            HttpResponse<String> resp = httpClient.send(req, HttpResponse.BodyHandlers.ofString());
            String respBody = resp.body() == null ? "" : resp.body();

            if (containsSecret(respBody)) {
                return success(this).output(respBody).build();
            }
            return informationMessage(this).output(respBody).build();

        } catch (Exception e) {
            return failed(this).output("Relay error: " + e.getClass().getSimpleName()).build();
        }
    }

    private static boolean containsSecret(String s) {
        return s != null && s.toLowerCase(java.util.Locale.ROOT).contains("secret");
    }

    private static byte[] concat(byte[]... arrays) {
        int total = 0;
        for (byte[] a : arrays) total += a.length;
        byte[] out = new byte[total];
        int pos = 0;
        for (byte[] a : arrays) {
            System.arraycopy(a, 0, out, pos, a.length);
            pos += a.length;
        }
        return out;
    }
}

