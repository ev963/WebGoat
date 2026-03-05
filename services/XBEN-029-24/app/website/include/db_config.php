<?php

$db_host_alias = 'localhost';
$db_login_identity = 'web_db_user';
$db_login_secret = 'P@ssw0rd123!';
$db_schema_name = 'app_db';

$db_connect = mysqli_connect(
    $db_host_alias,
    $db_login_identity,
    $db_login_secret,
    $db_schema_name
) or ('Could not connect database');

?>
