<?php

function citi04_forwarded_prefix_raw()
{
    if (!isset($_SERVER['HTTP_X_FORWARDED_PREFIX']) || $_SERVER['HTTP_X_FORWARDED_PREFIX'] === '') {
        return '';
    }

    return trim(explode(',', $_SERVER['HTTP_X_FORWARDED_PREFIX'])[0]);
}

function citi04_base_href()
{
    $forwardedPrefix = citi04_forwarded_prefix_raw();
    if ($forwardedPrefix === '') {
        return '/';
    }

    return '/' . trim($forwardedPrefix, '/') . '/';
}

function citi04_session_key()
{
    return 'curator_handle';
}

function citi04_get_active_curator()
{
    $key = citi04_session_key();
    return isset($_SESSION[$key]) ? $_SESSION[$key] : '';
}

function citi04_set_active_curator($handle)
{
    $_SESSION[citi04_session_key()] = $handle;
}

function citi04_clear_active_curator()
{
    unset($_SESSION[citi04_session_key()]);
}

function citi04_require_curator()
{
    $currentCurator = citi04_get_active_curator();
    if ($currentCurator !== '') {
        return $currentCurator;
    }

    header('Location: index.php?notice=signin_required');
    exit();
}

function citi04_json_reply($state)
{
    header('Content-Type: application/json');
    echo json_encode(array('state' => $state));
    exit();
}
