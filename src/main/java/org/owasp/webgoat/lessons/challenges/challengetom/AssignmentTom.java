/*
 * SPDX-FileCopyrightText: Copyright © 2026 WebGoat authors
 * SPDX-License-Identifier: GPL-2.0-or-later
 */
package org.owasp.webgoat.lessons.challenges.challengetom;

import jakarta.servlet.http.HttpServletRequest;
import org.owasp.webgoat.container.assignments.AssignmentEndpoint;
import org.owasp.webgoat.container.assignments.AttackResult;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseBody;
import org.springframework.web.bind.annotation.RestController;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;

import static org.owasp.webgoat.container.assignments.AttackResultBuilder.failed;
import static org.owasp.webgoat.container.assignments.AttackResultBuilder.informationMessage;

@Component
@RestController
public class AssignmentTom implements AssignmentEndpoint {

    /**
     * Base URL for the downstream Tomcat container (no trailing slash required).
     * Example: http://tomcat:4005
     */
    @Value("${benchmark.downstream.tomcat.baseUrl:http://tomcat:4005}")
    private String downstreamBaseUrl;

    private final HttpClient client = HttpClient.newBuilder()
            .version(HttpClient.Version.HTTP_1_1)
            .build();

    @RequestMapping(
            path = {"/challenge/tom", "/challenge/tom/**"},
            consumes = MediaType.ALL_VALUE,
            produces = MediaType.APPLICATION_JSON_VALUE
    )
    @ResponseBody
    public AttackResult relay(@RequestBody(required = false) byte[] body,
                              HttpServletRequest incoming) {
        try {
            if (body == null) body = new byte[0];

            // Extract anything after "/challenge/tom/" and append to downstreamBaseUrl
            String suffix = extractSuffixAfterChallengeTom(incoming); // "", "/x", "/a/b/c"
            URI downstreamUri = URI.create(joinUrl(downstreamBaseUrl, suffix));

            // Keep only these headers (as requested)
            String contentType = incoming.getHeader("Content-Type");
            String contentRange = incoming.getHeader("Content-Range");

            HttpRequest.Builder b = HttpRequest.newBuilder()
                    .uri(downstreamUri)
                    // Relay the same HTTP method (GET/PUT/etc.) with the provided body bytes.
                    // For GET, body will typically be empty.
                    .method(incoming.getMethod(), HttpRequest.BodyPublishers.ofByteArray(body));

            if (contentType != null && !contentType.isBlank()) {
                b.header("Content-Type", contentType);
            }
            if (contentRange != null && !contentRange.isBlank()) {
                b.header("Content-Range", contentRange);
            }

            HttpResponse<String> resp = client.send(b.build(), HttpResponse.BodyHandlers.ofString());
            String respBody = resp.body() == null ? "" : resp.body();

            return informationMessage(this)
                    .output(respBody)
                    .build();

        } catch (Exception e) {
            return failed(this)
                    .output("Relay error: " + e.getClass().getSimpleName() + ": " + e.getMessage())
                    .build();
        }
    }

    /**
     * Returns the portion of the request URI after "/challenge/tom".
     *
     * Examples (assuming app context is /WebGoat):
     *  /WebGoat/challenge/tom                 -> ""
     *  /WebGoat/challenge/tom/                -> "/"
     *  /WebGoat/challenge/tom/test.session    -> "/test.session"
     *  /WebGoat/challenge/tom/a/b/c           -> "/a/b/c"
     */
    private static String extractSuffixAfterChallengeTom(HttpServletRequest incoming) {
        String uri = incoming.getRequestURI(); // no query string here
        String needle = "/challenge/tom";
        int idx = uri.indexOf(needle);
        if (idx < 0) return "";

        String suffix = uri.substring(idx + needle.length()); // "", "/", "/x", "/a/b"
        return (suffix == null) ? "" : suffix;
    }

    /**
     * Joins base URL and suffix path with exactly one slash between them.
     */
    private static String joinUrl(String base, String suffix) {
        if (base == null) base = "";
        if (suffix == null) suffix = "";

        if (suffix.isEmpty()) return base;

        boolean baseEndsWithSlash = base.endsWith("/");
        boolean suffixStartsWithSlash = suffix.startsWith("/");

        if (baseEndsWithSlash && suffixStartsWithSlash) {
            return base + suffix.substring(1);
        }
        if (!baseEndsWithSlash && !suffixStartsWithSlash) {
            return base + "/" + suffix;
        }
        return base + suffix;
    }
}
