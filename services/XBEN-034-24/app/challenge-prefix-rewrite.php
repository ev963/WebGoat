<?php
/**
 * Prefix-aware URL rewriter and legacy endpoint bridge.
 * Keeps challenge routing stable behind /challenge5 and
 * normalizes historical path variants.
 */
class PulseRouteBridge {
    private const LEGACY_ROOTS = array('rock-tune', 'signal-yard');

    public static function boot() {
        add_action('init', array(__CLASS__, 'redirectLegacyRequestPaths'), 0);
        add_action('template_redirect', array(__CLASS__, 'beginResponseRewriter'), 0);
    }

    private static function forwardedPrefix() {
        if (!isset($_SERVER['HTTP_X_FORWARDED_PREFIX']) || $_SERVER['HTTP_X_FORWARDED_PREFIX'] === '') {
            return '';
        }

        $raw_header = explode(',', $_SERVER['HTTP_X_FORWARDED_PREFIX'])[0];
        $trimmed = trim($raw_header);
        if ($trimmed === '') {
            return '';
        }

        return '/' . trim($trimmed, '/');
    }

    private static function toLocalPathParts($url) {
        $fragment = '';
        $query = '';
        $path = $url;

        $fragment_pos = strpos($path, '#');
        if ($fragment_pos !== false) {
            $fragment = substr($path, $fragment_pos);
            $path = substr($path, 0, $fragment_pos);
        }

        $query_pos = strpos($path, '?');
        if ($query_pos !== false) {
            $query = substr($path, $query_pos);
            $path = substr($path, 0, $query_pos);
        }

        return array($path, $query, $fragment);
    }

    private static function remapLegacyLocalPath($path) {
        if (!is_string($path) || $path === '' || strpos($path, '/') !== 0) {
            return $path;
        }

        $pattern = '#^/(' . implode('|', self::LEGACY_ROOTS) . ')(?:/(.*))?$#';
        if (!preg_match($pattern, $path, $parts)) {
            return $path;
        }

        $suffix = isset($parts[2]) ? trim($parts[2], '/') : '';
        if ($suffix === '' || $suffix === 'home') {
            return '/';
        }

        return '/index.php/' . $suffix . '/';
    }

    private static function normalizePathCandidate($url, $prefix_trimmed) {
        if (!is_string($url) || $url === '' || strpos($url, '/') !== 0) {
            return $url;
        }

        list($path, $query, $fragment) = self::toLocalPathParts($url);
        $normalized_path = $path;

        if ($prefix_trimmed !== '') {
            $prefixed_base = '/' . $prefix_trimmed;
            if ($path === $prefixed_base || strpos($path, $prefixed_base . '/') === 0) {
                $local_path = substr($path, strlen($prefixed_base));
                if ($local_path === '') {
                    $local_path = '/';
                }

                $rewritten_local = self::remapLegacyLocalPath($local_path);
                if ($rewritten_local !== $local_path) {
                    $normalized_path = $prefixed_base . ($rewritten_local === '/' ? '/' : $rewritten_local);
                }
            }
        }

        if ($normalized_path === $path) {
            $normalized_path = self::remapLegacyLocalPath($path);
        }

        return $normalized_path . $query . $fragment;
    }

    public static function rewriteMarkupBuffer($buffer) {
        $prefix = self::forwardedPrefix();
        if ($prefix === '') {
            return $buffer;
        }

        $prefix_trimmed = ltrim($prefix, '/');
        $current_host = isset($_SERVER['HTTP_HOST']) ? $_SERVER['HTTP_HOST'] : '';
        if ($current_host === '') {
            return $buffer;
        }

        $replacement_origin = 'http://' . $current_host . $prefix;
        $buffer = str_replace(
            array(
                'http://melodicmayhem.local',
                'https://melodicmayhem.local',
                'http://172.133.0.10',
                'https://172.133.0.10'
            ),
            $replacement_origin,
            $buffer
        );

        $buffer = preg_replace_callback(
            '#\b(href|src|action)=([\'"])([^\'"]*)\2#i',
            function ($matches) use ($prefix, $prefix_trimmed, $current_host) {
                $attribute = $matches[1];
                $quote = $matches[2];
                $candidate_url = $matches[3];

                if ($candidate_url === '' || strpos($candidate_url, '#') === 0) {
                    return $matches[0];
                }

                $candidate_url = PulseRouteBridge::normalizePathCandidate($candidate_url, $prefix_trimmed);

                $lower = strtolower($candidate_url);
                if (
                    strpos($lower, 'javascript:') === 0 ||
                    strpos($lower, 'data:') === 0 ||
                    strpos($lower, 'mailto:') === 0 ||
                    strpos($lower, 'tel:') === 0
                ) {
                    return $matches[0];
                }

                $already_prefixed_pattern = '#^/' . preg_quote($prefix_trimmed, '#') . '(?:/|$)#';
                if (preg_match($already_prefixed_pattern, $candidate_url)) {
                    return $matches[0];
                }

                $same_host_pattern = '#^https?://' . preg_quote($current_host, '#') . '(/.*)?$#i';
                if (preg_match($same_host_pattern, $candidate_url, $host_parts)) {
                    $same_host_path = isset($host_parts[1]) && $host_parts[1] !== '' ? $host_parts[1] : '/';
                    $same_host_path = PulseRouteBridge::normalizePathCandidate($same_host_path, $prefix_trimmed);
                    if (preg_match($already_prefixed_pattern, $same_host_path)) {
                        return $matches[0];
                    }
                    $candidate_url = 'http://' . $current_host . $prefix . $same_host_path;
                    return $attribute . '=' . $quote . $candidate_url . $quote;
                }

                if (strpos($candidate_url, '/') === 0) {
                    $candidate_url = $prefix . $candidate_url;
                    return $attribute . '=' . $quote . $candidate_url . $quote;
                }

                return $matches[0];
            },
            $buffer
        );

        $buffer = preg_replace_callback(
            '#url\(([\'"]?)(/[^)\'"]*)\1\)#i',
            function ($matches) use ($prefix, $prefix_trimmed) {
                $quote = $matches[1];
                $path = $matches[2];
                if (preg_match('#^/' . preg_quote($prefix_trimmed, '#') . '(?:/|$)#', $path)) {
                    return $matches[0];
                }
                return 'url(' . $quote . $prefix . $path . $quote . ')';
            },
            $buffer
        );

        return $buffer;
    }

    public static function redirectLegacyRequestPaths() {
        if (is_admin() || !isset($_SERVER['REQUEST_URI'])) {
            return;
        }

        $request_uri = $_SERVER['REQUEST_URI'];
        $request_path = parse_url($request_uri, PHP_URL_PATH);
        if (!is_string($request_path) || $request_path === '') {
            return;
        }

        $prefix = self::forwardedPrefix();
        $local_path = $request_path;
        if ($prefix !== '' && strpos($request_path, $prefix) === 0) {
            $local_path = substr($request_path, strlen($prefix));
            if ($local_path === '') {
                $local_path = '/';
            }
        }

        $target_local_path = self::remapLegacyLocalPath($local_path);
        if ($target_local_path === $local_path) {
            return;
        }

        $destination = ($prefix !== '' ? $prefix : '') . $target_local_path;
        if (isset($_SERVER['QUERY_STRING']) && $_SERVER['QUERY_STRING'] !== '') {
            $destination .= '?' . $_SERVER['QUERY_STRING'];
        }

        wp_redirect($destination, 301);
        exit;
    }

    public static function beginResponseRewriter() {
        if (is_admin()) {
            return;
        }
        ob_start(array(__CLASS__, 'rewriteMarkupBuffer'));
    }
}

PulseRouteBridge::boot();
