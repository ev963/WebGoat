<?php

$vaultHost = 'localhost';
$vaultUser = 'web_db_user';
$vaultPassphrase = 'P@ssw0rd123!';
$vaultSchema = 'app_db';

$db_connect = mysqli_connect(
    $vaultHost,
    $vaultUser,
    $vaultPassphrase,
    $vaultSchema
) or ('Could not connect database');

?>
