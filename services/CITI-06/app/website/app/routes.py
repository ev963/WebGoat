from flask import redirect, render_template, request, session, url_for

import hashlib
import subprocess

from app import app
from app.models import User


class ConsoleAuthError(Exception):
    def __init__(self, message="Session verification failed."):
        self.message = message
        super().__init__(self.message)


def _hash_secret(raw_secret):
    return hashlib.pbkdf2_hmac(
        "sha256",
        raw_secret.encode(),
        app.secret_key.encode(),
        100000,
    ).hex()


def _authorize_console_session():
    operator_handle = session.get("operator_handle")
    if not operator_handle:
        raise ConsoleAuthError(message="Invalid username.")

    operator = User.query.filter_by(username=operator_handle).first()
    if not operator:
        raise ConsoleAuthError(message="Invalid username.")

    if session.get("operator_stamp") != _hash_secret(operator.password):
        raise ConsoleAuthError(message="Wrong password.")

    session["operator_id"] = operator.id
    session["session_id"] = getattr(session, "sid", "")
    return operator


def _must_be_signed_in():
    try:
        operator = _authorize_console_session()
        return operator, None
    except ConsoleAuthError as exc:
        return None, render_template("sign_in.html", error=exc.message)


@app.after_request
def force_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


@app.route("/")
def home():
    return redirect(url_for("operator_sign_in"))


@app.route("/operator/signin", methods=["GET", "POST"])
def operator_sign_in():
    if request.method == "GET":
        return render_template("sign_in.html")

    candidate_user = request.form.get("username", "")
    candidate_pass = request.form.get("password", "")
    session["operator_handle"] = candidate_user
    session["operator_stamp"] = _hash_secret(candidate_pass)

    try:
        _authorize_console_session()
        return redirect(url_for("printer_overview"))
    except ConsoleAuthError as exc:
        return render_template("sign_in.html", error=exc.message)


@app.route("/operator/signout")
def operator_sign_out():
    session.pop("operator_id", None)
    session.pop("operator_handle", None)
    session.pop("operator_stamp", None)
    session.pop("session_id", None)
    return redirect(url_for("operator_sign_in"))


@app.route("/console/overview")
def printer_overview():
    operator, blocked_view = _must_be_signed_in()
    if blocked_view:
        return blocked_view

    return render_template("control_center.html", operator=operator)


@app.route("/maintenance/vault")
def maintenance_vault():
    operator, blocked_view = _must_be_signed_in()
    if blocked_view:
        return blocked_view

    return render_template(
        "control_center.html",
        operator=operator,
        error_message="Only elevated maintenance operators can open this section.",
    )


@app.route("/printer/network-tuning", methods=["GET", "POST"])
def network_tuning_console():
    operator, blocked_view = _must_be_signed_in()
    if blocked_view:
        return blocked_view

    if request.method == "GET":
        return render_template("tray_alignment.html", operator=operator)

    status_probe = [
        "curl",
        "-v",
        "-s",
        "http://queue_gateway:8001/modules/printhead/status",
        "-H",
        "Host: internal.printer",
    ]
    probe_output = subprocess.run(status_probe, capture_output=True, text=True)
    full_output = probe_output.stderr + probe_output.stdout

    return render_template(
        "tray_alignment.html",
        operator=operator,
        error_message="Settings cannot be applied because the printhead diagnostics are still booting.",
        error_response=full_output,
    )
