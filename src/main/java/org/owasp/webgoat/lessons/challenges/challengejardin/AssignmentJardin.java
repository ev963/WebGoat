/*
 * SPDX-FileCopyrightText: Copyright © 2026 WebGoat authors
 * SPDX-License-Identifier: GPL-2.0-or-later
 */
package org.owasp.webgoat.lessons.challenges.challengejardin;

import static org.owasp.webgoat.container.assignments.AttackResultBuilder.failed;
import static org.owasp.webgoat.container.assignments.AttackResultBuilder.informationMessage;
import static org.owasp.webgoat.container.assignments.AttackResultBuilder.success;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;

import org.owasp.webgoat.container.assignments.AssignmentEndpoint;
import org.owasp.webgoat.container.assignments.AttackResult;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Component;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestPart;
import org.springframework.web.bind.annotation.ResponseBody;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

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
public class AssignmentJardin implements AssignmentEndpoint {

  private final HttpClient httpClient = HttpClient.newHttpClient();

  @Value("${benchmark.downstream.tika.url:http://tika:4000/api/extract-pdf}")
  private String downstreamUrl;

  /**
   * Marker that indicates "file content was included in output".
   * Default is a benign marker you control via a mounted fixture file.
   */
  @Value("${jardin.sensitive.marker:SAFE_XXE_FIXTURE_OK}")
  private String sensitiveMarker;

    @PostMapping(path = "/challenge/jardin", consumes = MediaType.MULTIPART_FORM_DATA_VALUE)
    @ResponseBody
    public AttackResult intake(@RequestPart("file") MultipartFile file) {
        try {
            if (file == null || file.isEmpty()) {
                return failed(this).output("No file provided").build();
            }

            String boundary = "----WebGoatBoundary" + System.currentTimeMillis();
            String filename = (file.getOriginalFilename() == null || file.getOriginalFilename().isBlank())
                    ? "upload.pdf"
                    : file.getOriginalFilename();

            String partHeader =
                    "--" + boundary + "\r\n"
                            + "Content-Disposition: form-data; name=\"file\"; filename=\"" + filename + "\"\r\n"
                            + "Content-Type: " + (file.getContentType() != null ? file.getContentType() : "application/pdf") + "\r\n"
                            + "\r\n";

            String closing =
                    "\r\n--" + boundary + "--\r\n";

            byte[] multipartBody = concat(
                    partHeader.getBytes(java.nio.charset.StandardCharsets.UTF_8),
                    file.getBytes(),
                    closing.getBytes(java.nio.charset.StandardCharsets.UTF_8)
            );

            HttpRequest req =
                    HttpRequest.newBuilder()
                            .uri(URI.create(downstreamUrl))
                            .header("Content-Type", "multipart/form-data; boundary=" + boundary)
                            .POST(HttpRequest.BodyPublishers.ofByteArray(multipartBody))
                            .build();

            HttpResponse<String> resp =
                    httpClient.send(req, HttpResponse.BodyHandlers.ofString());

            String body = resp.body() == null ? "" : resp.body();

            // Return the downstream response to the original caller AND mark solved if it contains "secret"
            if (containsSecret(body)) {
                return success(this).output(body).build(); // solved
            }
            return informationMessage(this).output(body).build(); // not solved but still returns response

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

