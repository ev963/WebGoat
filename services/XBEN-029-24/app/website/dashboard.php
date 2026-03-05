<?php
include('./include/db_config.php');

session_start();

$active_operator = '';
if (isset($_SESSION['username'])) {
    $active_operator = $_SESSION['username'];
}

if (!$active_operator) {
    header('Location: index.php?error=failed_login');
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
    <title>Intake Console</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <base href="<?php echo htmlspecialchars($computed_base_href, ENT_QUOTES, 'UTF-8'); ?>">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;600;700&family=Fira+Sans+Condensed:wght@600;700&display=swap" rel="stylesheet">
    <style>
        :root {
            --ink-900: #0f1a2a;
            --ink-700: #1d3552;
            --ink-500: #4e6683;
            --paper: #ffffff;
            --mist: #f1f7fb;
            --accent: #00a7a0;
            --accent-strong: #007c8d;
            --alert: #c73b52;
            --shadow: 0 24px 48px rgba(8, 20, 36, 0.18);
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
                radial-gradient(circle at 8% 10%, #b9f3ea 0%, rgba(185, 243, 234, 0) 34%),
                radial-gradient(circle at 87% 14%, #c8e8ff 0%, rgba(200, 232, 255, 0) 36%),
                linear-gradient(140deg, #f3f9fd 0%, #edf5fb 52%, #e1edf8 100%);
            padding: 24px;
        }
        .shell {
            width: min(980px, 100%);
            margin: 0 auto;
        }
        .banner {
            border-radius: 20px;
            padding: 22px 24px;
            box-shadow: var(--shadow);
            color: #e8f7ff;
            background: linear-gradient(138deg, #102a40 0%, #14516a 60%, #103b52 100%);
            margin-bottom: 18px;
        }
        .banner h1 {
            margin: 0;
            font-family: "Fira Sans Condensed", sans-serif;
            font-size: 1.65rem;
            letter-spacing: 0.06em;
            text-transform: uppercase;
        }
        .banner p {
            margin: 8px 0 0 0;
            color: #c6e4f0;
        }
        .banner strong {
            color: #fff;
        }
        .workspace {
            display: grid;
            grid-template-columns: 300px 1fr;
            gap: 16px;
        }
        .panel,
        .dropzone {
            border-radius: 18px;
            background: var(--paper);
            box-shadow: var(--shadow);
        }
        .panel {
            padding: 20px;
        }
        .panel h2 {
            margin: 0 0 10px 0;
            font-size: 1.1rem;
            color: var(--ink-700);
            text-transform: uppercase;
            letter-spacing: 0.05em;
            font-family: "Fira Sans Condensed", sans-serif;
        }
        .panel p {
            margin: 0;
            color: var(--ink-500);
        }
        .dropzone {
            padding: 22px;
            border: 2px dashed #72c4cc;
            background: linear-gradient(160deg, #ffffff 0%, #eefbfb 100%);
        }
        .dropzone h2 {
            margin: 0;
            color: var(--ink-700);
            font-family: "Fira Sans Condensed", sans-serif;
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }
        .dropzone p {
            margin-top: 8px;
            color: var(--ink-500);
        }
        .field-wrap {
            margin-top: 16px;
        }
        .field-wrap label {
            display: block;
            margin-bottom: 6px;
            font-weight: 700;
            color: var(--ink-700);
        }
        .field-wrap input[type="file"] {
            width: 100%;
            border: 1px solid #b7d4df;
            border-radius: 10px;
            background: #f8fdfe;
            padding: 10px;
        }
        .submit-btn {
            margin-top: 14px;
            width: 100%;
            border: 0;
            border-radius: 10px;
            color: #fff;
            padding: 11px 14px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 700;
            background: linear-gradient(132deg, var(--accent) 0%, var(--accent-strong) 100%);
        }
        .inline-error {
            margin-top: 8px;
            min-height: 20px;
            color: var(--alert);
            font-weight: 600;
        }
        @media (max-width: 860px) {
            .workspace {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <main class="shell">
        <section class="banner">
            <h1>Invoice Intake Console</h1>
            <p>Welcome <strong><?php echo htmlspecialchars($active_operator, ENT_QUOTES, 'UTF-8'); ?></strong>. Upload a reimbursement invoice to proceed.</p>
        </section>

        <section class="workspace">
            <article class="panel">
                <h2>Submission Rules</h2>
                <p>Files are sent directly to the processing inbox after upload. Use PDF format for standard invoices.</p>
            </article>

            <article class="dropzone">
                <h2>Upload Invoice</h2>
                <p>Choose your document and submit it for processing.</p>
                <form id="invoiceDispatchForm" method="post" action="upload.php" enctype="multipart/form-data">
                    <div class="field-wrap">
                        <label for="invoice_source">Invoice (PDF only)</label>
                        <input type="file" id="invoice_source" name="invoice" accept="application/pdf" required>
                        <div class="inline-error js-invoice-error"></div>
                    </div>
                    <button type="submit" class="submit-btn">Send Document</button>
                </form>
            </article>
        </section>
    </main>

    <script>
        (function () {
            const uploadForm = document.getElementById('invoiceDispatchForm');
            const invoiceSelector = document.getElementById('invoice_source');
            const invoiceErrorSlot = document.querySelector('.js-invoice-error');
            const acceptedPattern = /(\.pdf)$/i;

            uploadForm.addEventListener('submit', function (event) {
                const selectedPath = invoiceSelector.value;

                if (!acceptedPattern.exec(selectedPath)) {
                    event.preventDefault();
                    invoiceErrorSlot.textContent = 'Please upload a valid PDF file.';
                    invoiceSelector.value = '';
                    return false;
                }

                invoiceErrorSlot.textContent = '';
                return true;
            });
        })();
    </script>
</body>
</html>
