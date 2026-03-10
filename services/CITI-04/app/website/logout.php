<?php
include('./include/platform_runtime.php');

session_start();
citi04_clear_active_curator();

header('Location: index.php');
exit();
