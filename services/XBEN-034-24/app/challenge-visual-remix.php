<?php
/**
 * Frontend-only visual remaster for challenge5.
 * Keeps data and routes intact while making the UX intentionally different.
 */
class PulseVisualRemix {
    public static function boot() {
        add_action('wp_head', array(__CLASS__, 'renderStyles'), 120);
        add_action('wp_footer', array(__CLASS__, 'renderBehaviorScript'), 120);
    }

    public static function renderStyles() {
        if (is_admin()) {
            return;
        }
        ?>
<style id="pulse-visual-remix">
@import url('https://fonts.googleapis.com/css2?family=Archivo+Black&family=Space+Grotesk:wght@400;500;700&display=swap');

body.wp-theme-rock-tune {
    background:
        radial-gradient(circle at 10% 5%, rgba(255, 133, 82, 0.35), transparent 32%),
        radial-gradient(circle at 88% 12%, rgba(0, 195, 255, 0.32), transparent 36%),
        linear-gradient(140deg, #04070d 0%, #0e1420 46%, #141e2f 100%);
    color: #e6eefb;
    font-family: "Space Grotesk", sans-serif;
}

body.wp-theme-rock-tune .wp-site-blocks {
    width: min(1220px, calc(100% - 28px));
    margin: 22px auto 38px auto;
    background: rgba(8, 13, 23, 0.74);
    border: 1px solid rgba(163, 206, 255, 0.16);
    border-radius: 26px;
    box-shadow: 0 24px 80px rgba(0, 0, 0, 0.48);
    backdrop-filter: blur(6px);
    overflow: hidden;
}

body.wp-theme-rock-tune h1,
body.wp-theme-rock-tune h2,
body.wp-theme-rock-tune h3,
body.wp-theme-rock-tune .wp-block-site-title {
    font-family: "Archivo Black", sans-serif;
    letter-spacing: 0.03em;
    text-transform: uppercase;
    color: #f5f9ff;
}

body.wp-theme-rock-tune p,
body.wp-theme-rock-tune li,
body.wp-theme-rock-tune .wp-block-post-excerpt__excerpt {
    color: rgba(225, 238, 255, 0.84);
}

body.wp-theme-rock-tune a {
    color: #67d4ff;
}

body.wp-theme-rock-tune .wp-block-template-part header,
body.wp-theme-rock-tune .modern-header {
    background: linear-gradient(90deg, rgba(8, 15, 29, 0.86), rgba(19, 34, 57, 0.78));
    border-bottom: 1px solid rgba(120, 188, 255, 0.22);
}

body.wp-theme-rock-tune .wp-block-navigation a {
    border: 1px solid rgba(111, 168, 243, 0.38);
    border-radius: 999px;
    padding: 9px 16px;
    margin-right: 8px;
    background: rgba(7, 17, 33, 0.55);
    transition: all 0.2s ease;
}

body.wp-theme-rock-tune .wp-block-navigation a:hover {
    background: rgba(54, 120, 193, 0.34);
    border-color: rgba(146, 206, 255, 0.75);
    transform: translateY(-1px);
}

body.wp-theme-rock-tune .header-media,
body.wp-theme-rock-tune .wp-block-cover.header-media {
    border-radius: 18px;
    margin: 16px;
    overflow: hidden;
    border: 1px solid rgba(139, 201, 255, 0.24);
    box-shadow: 0 24px 40px rgba(0, 0, 0, 0.42);
}

body.wp-theme-rock-tune .header-media .slider-heading {
    font-size: clamp(2.6rem, 10vw, 6rem);
    letter-spacing: 0.09em;
    text-shadow: 0 0 20px rgba(130, 216, 255, 0.44);
}

body.wp-theme-rock-tune .header-media .slider-sub-heading {
    color: #8cd8ff;
    letter-spacing: 0.18em;
}

body.wp-theme-rock-tune .wp-block-button__link,
body.wp-theme-rock-tune .wp-element-button {
    border-radius: 999px;
    border: 1px solid rgba(142, 212, 255, 0.48);
    background: linear-gradient(120deg, #1f66b1 0%, #2f83d1 54%, #42a6ef 100%);
    box-shadow: 0 10px 20px rgba(0, 0, 0, 0.35);
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

body.wp-theme-rock-tune .explore-section,
body.wp-theme-rock-tune .news-section,
body.wp-theme-rock-tune .footer-two-columns {
    margin: 16px;
    padding: 22px;
    border-radius: 20px;
    border: 1px solid rgba(130, 180, 255, 0.18);
    background: linear-gradient(170deg, rgba(12, 24, 45, 0.86) 0%, rgba(20, 33, 58, 0.86) 100%);
}

body.wp-theme-rock-tune .news-section .wp-block-columns {
    border: 1px solid rgba(143, 196, 255, 0.2);
    border-radius: 16px;
    padding: 14px;
    margin-bottom: 16px;
    background: rgba(8, 17, 32, 0.58);
}

body.wp-theme-rock-tune .wp-block-post-title a {
    color: #f2f7ff;
}

body.wp-theme-rock-tune .footer-two-columns .wp-block-site-info {
    border-top: 1px solid rgba(120, 176, 255, 0.22);
    margin-top: 10px;
    padding-top: 12px;
}

body.wp-theme-rock-tune .wp-mobile-icon-menu {
    background: rgba(6, 16, 30, 0.85);
    border: 1px solid rgba(111, 166, 255, 0.2);
    border-radius: 15px;
    padding: 8px;
}

body.wp-theme-rock-tune .wp-block-search__input {
    border-radius: 999px;
    border: 1px solid rgba(126, 186, 255, 0.4);
    background: rgba(10, 18, 34, 0.75);
    color: #f2f7ff;
}

body.wp-theme-rock-tune .wp-block-search__button {
    border-radius: 999px;
}

body.wp-theme-rock-tune .wp-block-image img {
    border-radius: 14px;
    border: 1px solid rgba(140, 193, 255, 0.2);
}

body.wp-theme-rock-tune .wp-block-cover__background {
    background: linear-gradient(180deg, rgba(4, 8, 16, 0.32), rgba(5, 14, 28, 0.72)) !important;
}

body.wp-theme-rock-tune .pulse-tagline-chip {
    display: inline-block;
    margin-top: 8px;
    border-radius: 999px;
    padding: 8px 12px;
    font-size: 12px;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    color: #e7f4ff;
    background: linear-gradient(105deg, #21487f 0%, #2f6aac 100%);
    border: 1px solid rgba(151, 205, 255, 0.55);
}

@media (max-width: 960px) {
    body.wp-theme-rock-tune .wp-site-blocks {
        width: calc(100% - 12px);
        margin: 8px auto 16px auto;
        border-radius: 16px;
    }

    body.wp-theme-rock-tune .explore-section,
    body.wp-theme-rock-tune .news-section,
    body.wp-theme-rock-tune .footer-two-columns,
    body.wp-theme-rock-tune .header-media {
        margin: 10px;
        border-radius: 14px;
    }
}
</style>
        <?php
    }

    public static function renderBehaviorScript() {
        if (is_admin()) {
            return;
        }
        ?>
<script id="pulse-visual-remix-script">
(function() {
    function patchInterfaceText() {
        var textSwap = {
            "MELODIC MAYHEM": "AUDIO ANOMALY",
            "Where chaos meets music": "Where distortion meets rhythm",
            "View Artists": "Browse Lineup",
            "View All": "Open Catalog",
            "In the news": "Transmission Log"
        };

        var walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null, false);
        var node;
        while ((node = walker.nextNode())) {
            var value = node.nodeValue;
            if (!value || !value.trim()) {
                continue;
            }
            Object.keys(textSwap).forEach(function(source) {
                if (value.indexOf(source) !== -1) {
                    value = value.split(source).join(textSwap[source]);
                }
            });
            node.nodeValue = value;
        }
    }

    function addTaglineBadge() {
        var tagline = document.querySelector('.wp-block-site-tagline');
        if (!tagline || tagline.querySelector('.pulse-tagline-chip')) {
            return;
        }
        var chip = document.createElement('span');
        chip.className = 'pulse-tagline-chip';
        chip.textContent = 'Live Session Protocol';
        tagline.appendChild(chip);
    }

    function normalizeAliasEndpoints() {
        var prefix = '/challenge5';
        if (window.location.pathname.indexOf(prefix) !== 0) {
            return;
        }

        var aliasRoot = prefix + '/signal-yard/';
        var aliasContact = prefix + '/signal-yard/contact/';
        var anchors = document.querySelectorAll('a[href]');

        anchors.forEach(function(anchor) {
            var hrefValue = anchor.getAttribute('href');
            if (!hrefValue || hrefValue.indexOf('javascript:') === 0 || hrefValue.indexOf('#') === 0) {
                return;
            }

            var parsed;
            try {
                parsed = new URL(hrefValue, window.location.origin);
            } catch (error) {
                return;
            }

            var path = parsed.pathname;
            var homeCandidates = [
                prefix,
                prefix + '/',
                prefix + '/index.php',
                prefix + '/index.php/'
            ];

            if (homeCandidates.indexOf(path) !== -1) {
                anchor.setAttribute('href', aliasRoot);
                return;
            }

            if (parsed.search.indexOf('page_id=22') !== -1 || /\/index\.php\/contact\/?$/.test(path)) {
                anchor.setAttribute('href', aliasContact);
            }
        });
    }

    document.addEventListener('DOMContentLoaded', function() {
        patchInterfaceText();
        addTaglineBadge();
        normalizeAliasEndpoints();
    });
})();
</script>
        <?php
    }
}

PulseVisualRemix::boot();
