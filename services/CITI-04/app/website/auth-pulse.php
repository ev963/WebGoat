<?php
ini_set('display_errors', '0');
ini_set('display_startup_errors', '0');

ob_start();
include('./include/db_config.php');
include('./include/platform_runtime.php');

session_start();

if (isset($_POST['probe'])) {
    $handleToken = isset($_POST['handle_token']) ? $_POST['handle_token'] : '';
    $vaultPhrase = isset($_POST['vault_phrase']) ? $_POST['vault_phrase'] : '';

    $profileProbe = mysqli_query(
        $db_connect,
        "SELECT username FROM users WHERE username = '$handleToken'"
    );

    if ($profileProbe && mysqli_num_rows($profileProbe) == 1) {
        $resolvedHandle = '';
        while ($profileRow = mysqli_fetch_array($profileProbe)) {
            $resolvedHandle = $profileRow['username'];
        }

        $gateProbe = mysqli_query(
            $db_connect,
            "SELECT user_id FROM users WHERE username = '$resolvedHandle' AND password = MD5(CONCAT(MD5('$vaultPhrase'), MD5('$resolvedHandle'))) LIMIT 1"
        );

        ob_end_clean();

        if ($gateProbe && mysqli_num_rows($gateProbe) == 1) {
            citi04_set_active_curator($handleToken);
            citi04_json_reply('cleared');
        }

        citi04_json_reply('no-passcode');
    }

    ob_end_clean();
    citi04_json_reply('no-handle');
}

citi04_json_reply('no-handle');
