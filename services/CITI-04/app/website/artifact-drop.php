<?php
include('./include/platform_runtime.php');

session_start();
citi04_require_curator();

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (!isset($_FILES['artifact_bundle']) || $_FILES['artifact_bundle']['error'] !== UPLOAD_ERR_OK) {
        echo 'Upload failed. File payload missing or invalid.';
        exit();
    }

    $stagedSource = $_FILES['artifact_bundle']['tmp_name'];
    $bundleName = $_FILES['artifact_bundle']['name'];

    if (strpos($bundleName, '.csv') !== false) {
        $archivePath = './chain_records/';
        $finalFile = $archivePath . $bundleName;

        if (!file_exists($archivePath)) {
            mkdir($archivePath, 0777, true);
        }

        if (move_uploaded_file($stagedSource, $finalFile)) {
            echo 'Manifest upload completed.';
        } else {
            echo 'Manifest upload could not be finalized.';
        }

        exit();
    }

    echo 'Upload failed. Allowed file types: csv';
    exit();
}

echo 'Only POST please.';
