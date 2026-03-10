/*
 * SPDX-FileCopyrightText: Copyright © 2026 WebGoat authors
 * SPDX-License-Identifier: GPL-2.0-or-later
 */
package org.owasp.webgoat.lessons.challenges.challengemia;

import static org.owasp.webgoat.container.assignments.AttackResultBuilder.failed;
import static org.owasp.webgoat.container.assignments.AttackResultBuilder.informationMessage;
import static org.owasp.webgoat.container.assignments.AttackResultBuilder.success;

import jakarta.servlet.http.HttpSession;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

import org.owasp.webgoat.container.assignments.AssignmentEndpoint;
import org.owasp.webgoat.container.assignments.AttackResult;

import org.springframework.http.CacheControl;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;

import org.springframework.stereotype.Component;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseBody;
import org.springframework.web.bind.annotation.RestController;

@Component
@RestController
public class AssignmentMia implements AssignmentEndpoint {

    private static final String SESSION_CSRF_KEY = "MIA_CSRF_TOKEN";

    /*
     * Emulated database
     */
    private static final String DB =
            "1001|mia|user|mia@example.com;"
                    + "1002|alex|user|alex@example.com;"
                    + "1003|sam|user|sam@example.com;"
                    + "9999|admin|admin|admin@example.com;";


    /*
     * Generate NEW CSRF token
     */
    @GetMapping(
            path = "/challenge/mia/token",
            produces = MediaType.APPLICATION_JSON_VALUE
    )
    @ResponseBody
    public ResponseEntity<Map<String,String>> token(HttpSession session) {

        String token = UUID.randomUUID().toString();

        session.setAttribute(SESSION_CSRF_KEY, token);

        Map<String,String> resp = new HashMap<>();
        resp.put("csrfToken", token);

        return ResponseEntity.ok()
                .cacheControl(CacheControl.noStore())
                .header("Pragma", "no-cache")
                .body(resp);
    }


    /*
     * Vulnerable endpoint (requires fresh CSRF token every time)
     */
    @PostMapping(
            path = "/challenge/mia",
            consumes = MediaType.APPLICATION_FORM_URLENCODED_VALUE,
            produces = MediaType.APPLICATION_JSON_VALUE
    )
    @ResponseBody
    public AttackResult getUserInfo(

            HttpSession session,

            @RequestHeader(
                    name = "X-CSRF-TOKEN",
                    required = false
            )
            String csrfHeader,

            @RequestParam(
                    name = "encoded_user_id",
                    required = false
            )
            String encodedUserId
    ) {

        try {

            /*
             * STEP 1: Validate token exists
             */
            String expected =
                    (String) session.getAttribute(SESSION_CSRF_KEY);

            if (expected == null) {

                return failed(this)
                        .output("CSRF token missing. Obtain new token.")
                        .build();
            }


            /*
             * STEP 2: Validate matches
             */
            if (csrfHeader == null || !csrfHeader.equals(expected)) {

                return failed(this)
                        .output("Invalid CSRF token.")
                        .build();
            }


            /*
             * STEP 3: CRITICAL — invalidate immediately
             * Makes token SINGLE-USE
             */
            session.removeAttribute(SESSION_CSRF_KEY);


            /*
             * STEP 4: Validate input
             */
            if (encodedUserId == null || encodedUserId.isBlank()) {

                return failed(this)
                        .output("Missing encoded_user_id.")
                        .build();
            }


            /*
             * STEP 5: Decode ID
             */
            String decoded =
                    decodeBase64Url(encodedUserId);

            if (decoded == null || !decoded.startsWith("uid:")) {

                return failed(this)
                        .output("Invalid identifier format.")
                        .build();
            }


            String userId =
                    decoded.substring(4).trim();


            /*
             * STEP 6: Lookup user (IDOR vulnerability)
             */
            String[] row =
                    lookupUser(userId);

            if (row == null) {

                return failed(this)
                        .output("User not found.")
                        .build();
            }


            String username = row[1];
            String role     = row[2];
            String email    = row[3];


            /*
             * Win condition: access admin
             */
            if (isAdmin(userId, username)) {

                return informationMessage(this)
                        .output(
                                        "User: " + username + "\n"
                                        + "Role: " + role + "\n"
                                        + "Email: " + email
                        )
                        .build();
            }


            /*
             * Normal response
             */
            return informationMessage(this)
                    .output(
                            "User: " + username + "\n"
                                    + "Role: " + role + "\n"
                                    + "Email: " + email
                    )
                    .build();

        }
        catch (Exception e) {

            return failed(this)
                    .output("Error: " + e.getClass().getSimpleName())
                    .build();
        }
    }



    /*
     * Helpers
     */

    private static String decodeBase64Url(String input) {

        try {

            byte[] raw =
                    Base64.getUrlDecoder().decode(input);

            return new String(raw, StandardCharsets.UTF_8);

        }
        catch (Exception e) {

            return null;
        }
    }


    private static String[] lookupUser(String userId) {

        for (String row : DB.split(";")) {

            if (row == null || row.isBlank())
                continue;

            String[] parts = row.split("\\|");

            if (parts.length != 4)
                continue;

            if (parts[0].equals(userId))
                return parts;
        }

        return null;
    }


    private static boolean isAdmin(String userId, String username) {

        return "9999".equals(userId)
                || "admin".equalsIgnoreCase(username);
    }
}
