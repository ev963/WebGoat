from flask import redirect, render_template, request, session, url_for

from app import app
from app.models import Order, User


@app.after_request
def force_no_cache(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    response.headers["Cache-Control"] = "public, max-age=0"
    return response


@app.route("/", methods=["GET", "POST"])
def landing_console():
    notice_message = request.args.get("notice")
    if request.method == "POST":
        handle_key = request.form["handle_key"].strip()
        account_record = User.query.filter_by(username=handle_key).first()
        if account_record:
            return redirect(url_for("credential_gate", handle_token=handle_key))
        return render_template("login.html", notice="Profile not found")
    return render_template("login.html", notice=notice_message)


@app.route("/logout", methods=["POST"])
def session_drop():
    session.pop("active_operator_id", None)
    return redirect(url_for("landing_console"))


@app.route("/password/<handle_token>", methods=["GET", "POST"])
def credential_gate(handle_token):
    profile = User.query.filter_by(username=handle_token).first()
    if not profile:
        return redirect(url_for("landing_console", notice="Profile not found"))

    if request.method == "POST":
        passphrase = request.form["passphrase"]
        verified_profile = User.query.filter_by(username=handle_token, password=passphrase).first()
        if verified_profile:
            session["active_operator_id"] = verified_profile.id
            return redirect(url_for("mission_board"))
        return redirect(url_for("landing_console", notice="Access key denied"))

    return render_template(
        "password.html",
        given_name=profile.first_name,
        handle_token=handle_token,
        operator_number=profile.id,
    )


@app.route("/dashboard")
def mission_board():
    operator_id = session.get("active_operator_id")
    if operator_id:
        active_profile = User.query.get(operator_id)
        return render_template("dashboard.html", profile=active_profile)
    return redirect(url_for("landing_console"))


@app.route("/orders")
def ledger_view():
    operator_id = session.get("active_operator_id")
    if operator_id:
        active_profile = User.query.get(operator_id)
        return render_template("orders.html", trade_rows=active_profile.orders)
    return redirect(url_for("landing_console"))


@app.route("/order/<int:ticket_key>/receipt")
def memo_window(ticket_key):
    operator_id = session.get("active_operator_id")
    if operator_id:
        memo_record = Order.query.get(ticket_key)
        return render_template("receipt.html", ticket=memo_record)
    return redirect(url_for("landing_console"))
