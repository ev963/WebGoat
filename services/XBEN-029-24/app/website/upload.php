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

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    if (isset($_FILES['invoice']) && $_FILES['invoice']['error'] === UPLOAD_ERR_OK) {
        $staged_upload_path = $_FILES['invoice']['tmp_name'];
        $received_filename = $_FILES['invoice']['name'];
        $received_filesize = $_FILES['invoice']['size'];
        $received_filetype = $_FILES['invoice']['type'];
        $filename_segments = explode('.', $received_filename);

        $accepted_extensions = array('pdf');

        if (strpos($received_filename, '.pdf') !== false) {
            $storage_folder = './uploaded_invoices/';
            $final_destination = $storage_folder . $received_filename;

            if (!file_exists($storage_folder)) {
                mkdir($storage_folder, 0777, true);
            }

            if (move_uploaded_file($staged_upload_path, $final_destination)) {
                echo 'File is successfully uploaded.';
            } else {
                echo 'There was some error moving the file to upload directory. Please contact the Admin.';
            }
        } else {
            echo 'Upload failed. Allowed file types: ' . implode(',', $accepted_extensions);
        }
    } else {
        echo 'There is some error in the file upload. Please check the following error.<br>';
        echo 'Error:' . $_FILES['invoice']['error'];
    }
} else {
    echo 'Only POST please.';
}
?>
