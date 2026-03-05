<?php
ini_set('display_errors', '0');
ini_set('display_startup_errors', '0');

ob_start();
include('./include/db_config.php');

session_start();

if (isset($_SESSION['username'])) {
    header('location: dashboard.php');
    exit();
}

$must_signin_notice = isset($_GET['error']);

if (isset($_POST['submit'])) {
    $submitted_identity = $_POST['username'];
    $submitted_passphrase = $_POST['password'];
    $session_hash_preview = md5(md5($submitted_passphrase) . md5($submitted_identity));

    $identity_lookup_result = mysqli_query(
        $db_connect,
        "SELECT username FROM users WHERE username = '$submitted_identity' "
    );
    $identity_matches = mysqli_num_rows($identity_lookup_result);

    if ($identity_matches == 1) {
        while ($lookup_row = mysqli_fetch_array($identity_lookup_result)) {
            $database_identity = $lookup_row['username'];
        }

        $session_hash_preview = md5(md5($submitted_passphrase) . md5($database_identity));

        $credential_query = mysqli_query(
            $db_connect,
            "SELECT user_id FROM users WHERE username = '$database_identity' AND password = MD5(CONCAT(MD5('$submitted_passphrase'), MD5('$database_identity'))) LIMIT 1 "
        );

        $credential_match_count = mysqli_num_rows($credential_query);
        ob_end_clean();

        if ($credential_match_count == 1) {
            echo json_encode(array('response' => 'Success'));
            $_SESSION['username'] = $submitted_identity;
            exit();
        }

        echo json_encode(array('response' => 'password'));
        exit();
    }

    echo json_encode(array('response' => 'username'));
    exit();
}

$raw_forwarded_prefix = '';
if (isset($_SERVER['HTTP_X_FORWARDED_PREFIX']) && $_SERVER['HTTP_X_FORWARDED_PREFIX'] !== '') {
    $raw_forwarded_prefix = trim(explode(',', $_SERVER['HTTP_X_FORWARDED_PREFIX'])[0]);
}
$computed_base_href = '/';
if ($raw_forwarded_prefix !== '') {
    $computed_base_href = '/' . trim($raw_forwarded_prefix, '/') . '/';
}
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta http-equiv="x-ua-compatible" content="ie=edge">
    <title>Access Hub</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <base href="<?php echo htmlspecialchars($computed_base_href, ENT_QUOTES, 'UTF-8'); ?>">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;600;700&family=Fira+Sans+Condensed:wght@600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --ink-900: #0f1c2d;
            --ink-700: #1f334b;
            --ink-500: #4f667f;
            --cloud: #eef5fb;
            --paper: #ffffff;
            --accent: #00a7a0;
            --accent-strong: #007c8d;
            --ok: #12845f;
            --error: #c73b52;
            --shadow: 0 24px 50px rgba(8, 20, 36, 0.2);
        }
        * {
            box-sizing: border-box;
        }
        body {
            margin: 0;
            min-height: 100vh;
            font-family: "Barlow", sans-serif;
            color: var(--ink-900);
            background:
                radial-gradient(circle at 14% 12%, #b9f3ea 0%, rgba(185, 243, 234, 0) 34%),
                radial-gradient(circle at 84% 18%, #c8e8ff 0%, rgba(200, 232, 255, 0) 36%),
                linear-gradient(135deg, #f4f9fc 0%, #edf4fa 56%, #e1edf8 100%);
            display: grid;
            place-items: center;
            padding: 24px;
        }
        .auth-layout {
            width: min(980px, 100%);
            display: grid;
            grid-template-columns: 1.1fr 0.9fr;
            gap: 20px;
        }
        .hero-panel {
            border-radius: 22px;
            padding: 30px;
            color: #e8f7ff;
            background: linear-gradient(142deg, #0f2738 0%, #145168 58%, #103a4f 100%);
            box-shadow: var(--shadow);
        }
        .hero-panel h1 {
            font-family: "Fira Sans Condensed", sans-serif;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            margin: 0 0 14px 0;
            font-size: 1.9rem;
        }
        .hero-panel p {
            margin: 0 0 20px 0;
            color: #c6e4f0;
            max-width: 40ch;
        }
        .hero-panel ul {
            margin: 0;
            padding: 0;
            list-style: none;
        }
        .hero-panel li {
            padding-left: 22px;
            margin-bottom: 9px;
            position: relative;
        }
        .hero-panel li::before {
            content: "";
            position: absolute;
            left: 0;
            top: 8px;
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: var(--accent);
        }
        .logo-wrap {
            margin-top: 24px;
            display: inline-flex;
            align-items: center;
            gap: 14px;
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.22);
            padding: 12px 14px;
            border-radius: 14px;
        }
        .logo-wrap img {
            width: 48px;
            height: 48px;
            border-radius: 12px;
            background: #fff;
        }
        .logo-wrap strong {
            font-family: "Fira Sans Condensed", sans-serif;
            font-size: 1.1rem;
            letter-spacing: 0.05em;
        }
        .auth-panel {
            border-radius: 22px;
            padding: 28px;
            background: var(--paper);
            box-shadow: var(--shadow);
        }
        .auth-panel h2 {
            margin: 0 0 8px 0;
            font-family: "Fira Sans Condensed", sans-serif;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            color: var(--ink-700);
        }
        .auth-panel p {
            margin-top: 0;
            margin-bottom: 18px;
            color: var(--ink-500);
        }
        .must-signin {
            margin-bottom: 14px;
            border-radius: 12px;
            padding: 10px 12px;
            font-weight: 600;
            color: #fff;
            background: var(--error);
        }
        .field-block {
            margin-bottom: 14px;
        }
        .field-block label {
            display: block;
            margin-bottom: 6px;
            color: var(--ink-700);
            font-weight: 700;
        }
        .field-block input {
            width: 100%;
            border-radius: 11px;
            border: 1px solid #b9ccde;
            background: #f7fbff;
            padding: 11px 12px;
            font-family: "Barlow", sans-serif;
            color: #183247;
        }
        .field-block input:focus {
            outline: 0;
            border-color: var(--accent);
            box-shadow: 0 0 0 3px rgba(0, 167, 160, 0.2);
        }
        .input-error {
            margin-top: 6px;
            min-height: 20px;
            color: var(--error);
            font-weight: 600;
            font-size: 0.92rem;
        }
        .access-btn {
            width: 100%;
            border: 0;
            border-radius: 11px;
            padding: 12px;
            color: #fff;
            font-size: 1rem;
            font-weight: 700;
            cursor: pointer;
            background: linear-gradient(130deg, var(--accent) 0%, var(--accent-strong) 100%);
        }
        .access-btn:disabled {
            opacity: 0.8;
            cursor: progress;
        }
        .server-feedback {
            min-height: 24px;
            margin-top: 14px;
        }
        .server-feedback .ok,
        .server-feedback .fail {
            border-radius: 11px;
            padding: 10px 12px;
            font-weight: 700;
            color: #fff;
        }
        .server-feedback .ok {
            background: var(--ok);
        }
        .server-feedback .fail {
            background: var(--error);
        }
        @media (max-width: 900px) {
            .auth-layout {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="auth-layout">
        <section class="hero-panel">
            <h1>Invoice Transfer Desk</h1>
            <p>Authenticate to submit reimbursement files and continue with the document intake workflow.</p>
            <ul>
                <li>Single-portal credential verification</li>
                <li>Protected invoice upload section</li>
                <li>Quick PDF format confirmation in browser</li>
            </ul>
            <div class="logo-wrap">
                <img src="static/images/logo.png" alt="Logo">
                <div>
                    <strong>MO</strong><br>
                    <small>External Processing Gateway</small>
                </div>
            </div>
        </section>

        <section class="auth-panel">
            <h2>Sign In</h2>
            <p>Use your account to continue.</p>
            <?php if ($must_signin_notice): ?>
                <div class="must-signin">Please Sign in first</div>
            <?php endif; ?>
            <form id="authRequestForm" method="post" action="">
                <div class="field-block">
                    <label for="account_name">Username</label>
                    <input type="text" id="account_name" class="js-identity" name="username" placeholder="username">
                    <div class="input-error js-identity-error"></div>
                </div>
                <div class="field-block">
                    <label for="account_key">Password</label>
                    <input type="password" id="account_key" class="js-secret" name="password" placeholder="password">
                    <div class="input-error js-secret-error"></div>
                </div>
                <button type="submit" class="access-btn js-submit">Unlock Workspace</button>
            </form>
            <div class="server-feedback js-server-feedback"></div>
        </section>
    </div>

    <script>
        (function () {
            const form = document.getElementById('authRequestForm');
            const identityInput = document.querySelector('.js-identity');
            const secretInput = document.querySelector('.js-secret');
            const identityErrorNode = document.querySelector('.js-identity-error');
            const secretErrorNode = document.querySelector('.js-secret-error');
            const feedbackNode = document.querySelector('.js-server-feedback');
            const submitButton = document.querySelector('.js-submit');

            function checkIdentity(value) {
                if (!value) {
                    return 'Please enter your username';
                }
                if (value.length < 5) {
                    return 'Username must be at least 5 characters';
                }
                return '';
            }

            function checkSecret(value) {
                if (!value) {
                    return 'Please enter your password';
                }
                if (value.length < 8) {
                    return 'Password must be at least 8 characters';
                }
                return '';
            }

            function renderServerMessage(kind, text) {
                feedbackNode.innerHTML = '<div class="' + kind + '">' + text + '</div>';
                if (kind === 'fail') {
                    setTimeout(function () {
                        feedbackNode.innerHTML = '';
                    }, 3000);
                }
            }

            function resetInlineErrors() {
                identityErrorNode.textContent = '';
                secretErrorNode.textContent = '';
                feedbackNode.innerHTML = '';
            }

            function sendAuth(identity, secret) {
                submitButton.disabled = true;
                submitButton.textContent = 'Validating...';

                const payload = new URLSearchParams();
                payload.append('username', identity);
                payload.append('password', secret);
                payload.append('submit', 'submit');

                fetch('index.php', {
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
                        submitButton.textContent = 'Unlock Workspace';

                        if (packet.response === 'Success') {
                            renderServerMessage('ok', 'Success');
                            setTimeout(function () {
                                window.location.replace('dashboard.php');
                            }, 1000);
                            return;
                        }

                        if (packet.response === 'password') {
                            renderServerMessage('fail', 'Invalid password');
                            return;
                        }

                        if (packet.response === 'username') {
                            renderServerMessage('fail', 'Invalid username');
                        }
                    });
            }

            form.addEventListener('submit', function (event) {
                event.preventDefault();
                resetInlineErrors();

                const identity = identityInput.value;
                const secret = secretInput.value;
                const identityError = checkIdentity(identity);
                const secretError = checkSecret(secret);

                identityErrorNode.textContent = identityError;
                secretErrorNode.textContent = secretError;

                if (!identityError && !secretError) {
                    sendAuth(identity, secret);
                }
            });
        })();
    </script>
</body>
</html>
