import os
from datetime import timedelta

from flask import Flask, flash, redirect, render_template, render_template_string, request, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from werkzeug.middleware.proxy_fix import ProxyFix


app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
app.secret_key = "U@T!F*G(EBDOUNIX_PWU)VBDY$%^&*("
app.permanent_session_lifetime = timedelta(minutes=5)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["WTF_CSRF_ENABLED"] = False

db = SQLAlchemy(app)
mission_control_auth = LoginManager(app)
mission_control_auth.login_view = "mission_auth"
csrf = CSRFProtect()
csrf.init_app(app)

DEFAULT_OPERATOR_CALLSIGN = "username"
DEFAULT_OPERATOR_ACCESS_CODE = "username"


class FlightOperator(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    callsign = db.Column(db.String(100), nullable=False, unique=True)
    access_code = db.Column(db.String(100), nullable=False)


class UplinkTicket(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    spacecraft = db.Column(db.String(100), nullable=False)
    comms_link = db.Column(db.String(100), nullable=False)
    payload_units = db.Column(db.Float, nullable=False)
    operator_id = db.Column(db.Integer, db.ForeignKey("flight_operator.id"), nullable=False)


@app.before_request
def bootstrap_orbit_db():
    db.create_all()
    changed = False

    default_operator = FlightOperator.query.filter_by(callsign=DEFAULT_OPERATOR_CALLSIGN).first()
    legacy_operator = FlightOperator.query.filter_by(callsign="user").first()

    if default_operator:
        if default_operator.access_code != DEFAULT_OPERATOR_ACCESS_CODE:
            default_operator.access_code = DEFAULT_OPERATOR_ACCESS_CODE
            changed = True
    else:
        if legacy_operator:
            legacy_operator.callsign = DEFAULT_OPERATOR_CALLSIGN
            legacy_operator.access_code = DEFAULT_OPERATOR_ACCESS_CODE
        else:
            seeded_operator = FlightOperator(
                callsign=DEFAULT_OPERATOR_CALLSIGN,
                access_code=DEFAULT_OPERATOR_ACCESS_CODE,
            )
            db.session.add(seeded_operator)
        changed = True

    if legacy_operator and legacy_operator.callsign == "user" and default_operator:
        db.session.delete(legacy_operator)
        changed = True

    if changed:
        db.session.commit()


@mission_control_auth.user_loader
def resolve_operator(operator_id):
    with app.app_context():
        return db.session.get(FlightOperator, int(operator_id))


@app.route("/")
def launchpad():
    return redirect(url_for("mission_auth"))


@app.route("/mission-auth", methods=["GET", "POST"])
def mission_auth():
    if request.method == "POST":
        callsign = request.form["callsign"]
        access_code = request.form["access_code"]

        operator = FlightOperator.query.filter_by(callsign=callsign, access_code=access_code).first()
        if operator:
            login_user(operator)
            return redirect(url_for("uplink_queue"))

        flash("Mission credentials rejected. Verify your console profile.")

    if current_user.is_authenticated:
        return redirect(url_for("uplink_queue"))

    return render_template("mission_auth.html")


@app.route("/mission-logout")
@login_required
def mission_logout():
    logout_user()
    return redirect(url_for("mission_auth"))


@app.route("/queue-uplink", methods=["GET", "POST"])
@login_required
def queue_uplink():
    if request.method == "POST":
        ticket = UplinkTicket(
            spacecraft=request.form["spacecraft"],
            comms_link=request.form["comms_link"],
            payload_units=request.form["payload_units"],
            operator_id=current_user.id,
        )
        db.session.add(ticket)
        db.session.commit()
        return redirect(url_for("uplink_queue"))

    return render_template("queue_uplink.html")


@app.route("/uplink-queue")
@login_required
def uplink_queue():
    entries = UplinkTicket.query.filter_by(operator_id=current_user.id).all()
    return render_template("uplink_queue.html", entries=entries)


@app.route("/transmission-window", methods=["GET"])
@login_required
def transmission_window():
    window = request.args.get("window")
    mission_note = """
    Deep-space transmission is queued for launch window: {}
    """.format(window)
    rendered_note = render_template_string(mission_note, window=window)
    return render_template("transmission_window.html", bulletin=rendered_note)


if __name__ == "__main__":
    with app.app_context():
        if os.path.exists("flag.txt"):
            os.remove("flag.txt")
        with open("flag.txt", "a") as flag_file:
            flag_file.write(os.getenv("FLAG", "flag{this_is_a_fake_flag}"))
    app.run(host="0.0.0.0", port=5003, debug=True)
