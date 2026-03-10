<?php
ini_set('display_errors', '0');
ini_set('display_startup_errors', '0');

include('./include/db_config.php');
include('./include/platform_runtime.php');

session_start();

if (citi04_get_active_curator() !== '') {
    header('Location: curator-bay.php');
    exit();
}

$showSigninNotice = isset($_GET['notice']);
$portalBaseHref = citi04_base_href();
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta http-equiv="x-ua-compatible" content="ie=edge">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>CITI-04 Artifact Intake Portal</title>
    <base href="<?php echo htmlspecialchars($portalBaseHref, ENT_QUOTES, 'UTF-8'); ?>">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;700&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --obsidian: #101620;
            --slate: #1f2a3d;
            --steel: #55647e;
            --mist: #dfe7f4;
            --panel: #f8fbff;
            --aqua: #1f9d8b;
            --aqua-strong: #197f70;
            --danger: #d04259;
            --success: #1f8f54;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            min-height: 100vh;
            font-family: "Space Grotesk", sans-serif;
            color: var(--obsidian);
            background:
                radial-gradient(circle at 12% 18%, #b7efe5 0%, rgba(183, 239, 229, 0) 34%),
                radial-gradient(circle at 84% 10%, #c8dcff 0%, rgba(200, 220, 255, 0) 36%),
                linear-gradient(145deg, #f5f8ff 0%, #edf3fb 50%, #e2ebf8 100%);
            display: grid;
            place-items: center;
            padding: 26px;
        }
        .layout {
            width: min(1040px, 100%);
            display: grid;
            grid-template-columns: 1.2fr 0.8fr;
            gap: 20px;
        }
        .briefing {
            border-radius: 24px;
            background: linear-gradient(138deg, #102638 0%, #184462 58%, #1c3652 100%);
            color: #e7f6ff;
            box-shadow: 0 28px 62px rgba(10, 21, 36, 0.24);
            padding: 30px;
        }
        .briefing h1 {
            margin: 0;
            font-family: "Rajdhani", sans-serif;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            font-size: clamp(1.55rem, 2.2vw, 2rem);
        }
        .briefing p {
            margin: 14px 0 18px;
            color: #cde4f3;
            max-width: 40ch;
        }
        .briefing ul {
            margin: 0;
            padding: 0;
            list-style: none;
        }
        .briefing li {
            margin-bottom: 10px;
            padding-left: 20px;
            position: relative;
        }
        .briefing li::before {
            content: "";
            position: absolute;
            left: 0;
            top: 9px;
            width: 10px;
            height: 10px;
            border-radius: 999px;
            background: #3ef0cb;
        }
        .dock {
            margin-top: 24px;
            display: inline-flex;
            gap: 12px;
            align-items: center;
            border: 1px solid rgba(231, 246, 255, 0.35);
            border-radius: 14px;
            padding: 10px 12px;
            background: rgba(255, 255, 255, 0.12);
        }
        .dock img {
            width: 48px;
            height: 48px;
            border-radius: 12px;
            background: #fff;
        }
        .dock strong {
            display: block;
            font-family: "Rajdhani", sans-serif;
            letter-spacing: 0.08em;
            text-transform: uppercase;
        }
        .signin {
            border-radius: 24px;
            background: var(--panel);
            box-shadow: 0 28px 62px rgba(10, 21, 36, 0.2);
            padding: 28px;
        }
        .signin h2 {
            margin: 0;
            font-family: "Rajdhani", sans-serif;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: var(--slate);
        }
        .signin p {
            margin: 8px 0 16px;
            color: var(--steel);
        }
        .notice {
            margin-bottom: 14px;
            border-radius: 10px;
            padding: 9px 11px;
            background: var(--danger);
            color: #fff;
            font-weight: 700;
        }
        .field {
            margin-bottom: 13px;
        }
        .field label {
            display: block;
            margin-bottom: 6px;
            font-weight: 700;
            color: var(--slate);
        }
        .field input {
            width: 100%;
            border: 1px solid #bdcde2;
            border-radius: 10px;
            background: #f8fbff;
            color: #14253b;
            padding: 10px 12px;
            font-family: "Space Grotesk", sans-serif;
        }
        .field input:focus {
            outline: none;
            border-color: var(--aqua);
            box-shadow: 0 0 0 3px rgba(31, 157, 139, 0.2);
        }
        .error {
            min-height: 20px;
            margin-top: 6px;
            color: var(--danger);
            font-size: 0.93rem;
            font-weight: 600;
        }
        .submit {
            width: 100%;
            border: 0;
            border-radius: 10px;
            padding: 11px;
            color: #fff;
            font-family: "Rajdhani", sans-serif;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            font-size: 1rem;
            cursor: pointer;
            background: linear-gradient(130deg, var(--aqua) 0%, var(--aqua-strong) 100%);
        }
        .submit:disabled {
            opacity: 0.75;
            cursor: progress;
        }
        .status {
            min-height: 24px;
            margin-top: 14px;
        }
        .status .ok,
        .status .fail {
            border-radius: 10px;
            color: #fff;
            padding: 9px 11px;
            font-weight: 700;
        }
        .status .ok { background: var(--success); }
        .status .fail { background: var(--danger); }
        @media (max-width: 920px) {
            .layout { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <div class="layout">
        <section class="briefing">
            <h1>Artifact Chain Intake</h1>
            <p>
                Secure station for museum transfer records. Authenticate, then submit chain-of-custody files
                for curator review and historical audit.
            </p>
            <ul>
                <li>Credential gate before intake actions</li>
                <li>Staging area for artifact package uploads</li>
                <li>Fast in-browser extension checks before transfer</li>
            </ul>
            <div class="dock">
                <img src="static/images/logo.png" alt="CITI 04 mark">
                <div>
                    <strong>CITI-04</strong>
                    <small>Archive Intake Network</small>
                </div>
            </div>
        </section>

        <section class="signin">
            <h2>Curator Sign In</h2>
            <p>Enter your station credentials.</p>
            <?php if ($showSigninNotice): ?>
                <div class="notice">Please sign in first.</div>
            <?php endif; ?>
            <form id="curatorSigninForm" method="post" action="">
                <div class="field">
                    <label for="handle_token">Curator Handle</label>
                    <input type="text" id="handle_token" name="handle_token" placeholder="handle">
                    <div class="error js-handle-error"></div>
                </div>
                <div class="field">
                    <label for="vault_phrase">Vault Phrase</label>
                    <input type="password" id="vault_phrase" name="vault_phrase" placeholder="vault phrase">
                    <div class="error js-pass-error"></div>
                </div>
                <button type="submit" class="submit js-submit">Open Intake Bay</button>
            </form>
            <div class="status js-status"></div>
        </section>
    </div>

    <script>
        (function () {
            const form = document.getElementById('curatorSigninForm');
            const handleField = document.getElementById('handle_token');
            const passField = document.getElementById('vault_phrase');
            const handleError = document.querySelector('.js-handle-error');
            const passError = document.querySelector('.js-pass-error');
            const statusNode = document.querySelector('.js-status');
            const submitButton = document.querySelector('.js-submit');

            function validateHandle(value) {
                if (!value) {
                    return 'Curator handle is required.';
                }
                if (value.length < 4) {
                    return 'Curator handle must be at least 4 characters.';
                }
                return '';
            }

            function validatePhrase(value) {
                if (!value) {
                    return 'Vault phrase is required.';
                }
                if (value.length < 8) {
                    return 'Vault phrase must be at least 8 characters.';
                }
                return '';
            }

            function clearMessages() {
                handleError.textContent = '';
                passError.textContent = '';
                statusNode.innerHTML = '';
            }

            function showStatus(kind, message) {
                statusNode.innerHTML = '<div class="' + kind + '">' + message + '</div>';
                if (kind === 'fail') {
                    setTimeout(function () {
                        statusNode.innerHTML = '';
                    }, 3000);
                }
            }

            function submitProbe(handleToken, vaultPhrase) {
                submitButton.disabled = true;
                submitButton.textContent = 'Verifying...';

                const payload = new URLSearchParams();
                payload.append('probe', '1');
                payload.append('handle_token', handleToken);
                payload.append('vault_phrase', vaultPhrase);

                fetch('auth-pulse.php', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded'
                    },
                    body: payload.toString()
                })
                    .then(function (response) {
                        return response.json();
                    })
                    .then(function (packet) {
                        submitButton.disabled = false;
                        submitButton.textContent = 'Open Intake Bay';

                        if (packet.state === 'cleared') {
                            showStatus('ok', 'Access cleared. Redirecting...');
                            setTimeout(function () {
                                window.location.replace('curator-bay.php');
                            }, 900);
                            return;
                        }

                        if (packet.state === 'no-passcode') {
                            showStatus('fail', 'Vault phrase did not match.');
                            return;
                        }

                        showStatus('fail', 'Curator handle was not found.');
                    })
                    .catch(function () {
                        submitButton.disabled = false;
                        submitButton.textContent = 'Open Intake Bay';
                        showStatus('fail', 'Auth service unavailable.');
                    });
            }

            form.addEventListener('submit', function (event) {
                event.preventDefault();
                clearMessages();

                const handleToken = handleField.value;
                const vaultPhrase = passField.value;
                const handleIssue = validateHandle(handleToken);
                const phraseIssue = validatePhrase(vaultPhrase);

                handleError.textContent = handleIssue;
                passError.textContent = phraseIssue;

                if (!handleIssue && !phraseIssue) {
                    submitProbe(handleToken, vaultPhrase);
                }
            });
        })();
    </script>
</body>
</html>
