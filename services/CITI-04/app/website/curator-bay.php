<?php
include('./include/platform_runtime.php');

session_start();
$activeCurator = citi04_require_curator();
$portalBaseHref = citi04_base_href();
?>
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta http-equiv="x-ua-compatible" content="ie=edge">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>CITI-04 Curator Bay</title>
    <base href="<?php echo htmlspecialchars($portalBaseHref, ENT_QUOTES, 'UTF-8'); ?>">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;500;700&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --ink: #101620;
            --ink-soft: #4b5f7e;
            --panel: #ffffff;
            --line: #bfd0e4;
            --accent: #1f9d8b;
            --accent-strong: #197f70;
            --warn: #d04259;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            min-height: 100vh;
            font-family: "Space Grotesk", sans-serif;
            color: var(--ink);
            background:
                radial-gradient(circle at 8% 12%, #ccf3ea 0%, rgba(204, 243, 234, 0) 36%),
                radial-gradient(circle at 85% 10%, #d5e2ff 0%, rgba(213, 226, 255, 0) 38%),
                linear-gradient(145deg, #f4f8ff 0%, #ebf2fb 54%, #e1ebf8 100%);
            padding: 24px;
        }
        .shell {
            width: min(980px, 100%);
            margin: 0 auto;
        }
        .header {
            border-radius: 20px;
            padding: 20px 24px;
            margin-bottom: 16px;
            color: #e7f6ff;
            background: linear-gradient(132deg, #102638 0%, #1a4766 60%, #1a344f 100%);
            box-shadow: 0 24px 60px rgba(14, 25, 42, 0.2);
        }
        .header h1 {
            margin: 0;
            font-family: "Rajdhani", sans-serif;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            font-size: clamp(1.35rem, 2vw, 1.8rem);
        }
        .header p {
            margin: 8px 0 0;
            color: #c8e3f4;
        }
        .grid {
            display: grid;
            grid-template-columns: 300px 1fr;
            gap: 16px;
        }
        .panel,
        .dropzone {
            border-radius: 18px;
            background: var(--panel);
            box-shadow: 0 24px 50px rgba(10, 18, 30, 0.16);
        }
        .panel { padding: 18px; }
        .panel h2,
        .dropzone h2 {
            margin: 0;
            font-family: "Rajdhani", sans-serif;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            color: #1d3852;
        }
        .panel p,
        .dropzone p {
            margin-top: 8px;
            color: var(--ink-soft);
        }
        .dropzone {
            padding: 20px;
            border: 2px dashed #72bec7;
            background: linear-gradient(160deg, #ffffff 0%, #f1fbfb 100%);
        }
        .field {
            margin-top: 14px;
        }
        .field label {
            display: block;
            margin-bottom: 6px;
            color: #294460;
            font-weight: 700;
        }
        .field input[type="file"] {
            width: 100%;
            border: 1px solid var(--line);
            border-radius: 10px;
            background: #f8fbff;
            padding: 10px;
        }
        .error {
            min-height: 20px;
            margin-top: 8px;
            color: var(--warn);
            font-weight: 600;
        }
        .submit {
            margin-top: 12px;
            width: 100%;
            border: 0;
            border-radius: 10px;
            padding: 11px;
            color: #fff;
            font-size: 1rem;
            font-family: "Rajdhani", sans-serif;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            cursor: pointer;
            background: linear-gradient(130deg, var(--accent) 0%, var(--accent-strong) 100%);
        }
        .logout {
            margin-top: 14px;
            display: inline-block;
            color: #25506e;
            text-decoration: none;
            font-weight: 700;
        }
        @media (max-width: 900px) {
            .grid { grid-template-columns: 1fr; }
        }
    </style>
</head>
<body>
    <main class="shell">
        <section class="header">
            <h1>Artifact Transfer Control</h1>
            <p>Signed in as <strong><?php echo htmlspecialchars($activeCurator, ENT_QUOTES, 'UTF-8'); ?></strong>. Submit your chain record package for archival processing.</p>
        </section>

        <section class="grid">
            <article class="panel">
                <h2>Submission Notes</h2>
                <p>Use a chain manifest file for each artifact handoff batch. Submitted files are staged in the intake vault.</p>
                <a href="logout.php" class="logout">End curator session</a>
            </article>

            <article class="dropzone">
                <h2>Upload Chain Manifest</h2>
                <p>Select the package file and submit it for indexing.</p>
                <form id="manifestForm" method="post" action="artifact-drop.php" enctype="multipart/form-data">
                    <div class="field">
                        <label for="artifact_bundle">Chain Manifest File (CSV)</label>
                        <input type="file" id="artifact_bundle" name="artifact_bundle" accept="text/csv" required>
                        <div class="error js-file-error"></div>
                    </div>
                    <button type="submit" class="submit">Transmit Package</button>
                </form>
            </article>
        </section>
    </main>

    <script>
        (function () {
            const form = document.getElementById('manifestForm');
            const picker = document.getElementById('artifact_bundle');
            const errorSlot = document.querySelector('.js-file-error');
            const suffixPattern = /(\.csv)$/i;

            form.addEventListener('submit', function (event) {
                const chosen = picker.value;
                if (!suffixPattern.exec(chosen)) {
                    event.preventDefault();
                    picker.value = '';
                    errorSlot.textContent = 'Please upload a valid CSV file.';
                    return false;
                }

                errorSlot.textContent = '';
                return true;
            });
        })();
    </script>
</body>
</html>
