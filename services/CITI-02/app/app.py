from datetime import timedelta

from flask import Flask, flash, redirect, render_template, render_template_string, request, url_for
from flask_login import LoginManager, UserMixin, current_user, login_required, login_user, logout_user
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from sqlalchemy.exc import OperationalError
from werkzeug.middleware.proxy_fix import ProxyFix


class OrbitalConfig:
    secret_key = "U@T!F*G(EBDOUNIX_PWU)VBDY$%^&*("
    session_ttl_minutes = 5
    database_uri = "sqlite:///database.db"
    console_mission_id = "username"
    console_security_phrase = "password"
    legacy_console_ids = ("user", "test")


app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
app.secret_key = OrbitalConfig.secret_key
app.permanent_session_lifetime = timedelta(minutes=OrbitalConfig.session_ttl_minutes)
app.config["SQLALCHEMY_DATABASE_URI"] = OrbitalConfig.database_uri
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["WTF_CSRF_ENABLED"] = False

db = SQLAlchemy(app)
flight_login = LoginManager(app)
flight_login.login_view = "signal_gate"
csrf = CSRFProtect()
csrf.init_app(app)


class CrewIdentity(db.Model, UserMixin):
    __tablename__ = "flight_operator"

    id = db.Column(db.Integer, primary_key=True)
    mission_id = db.Column("callsign", db.String(100), nullable=False, unique=True)
    security_phrase = db.Column("access_code", db.String(100), nullable=False)


class RelayEntry(db.Model):
    __tablename__ = "uplink_ticket"

    id = db.Column(db.Integer, primary_key=True)
    target_vehicle = db.Column("spacecraft", db.String(100), nullable=False)
    uplink_channel = db.Column("comms_link", db.String(100), nullable=False)
    payload_mass = db.Column("payload_units", db.Float, nullable=False)
    crew_id = db.Column("operator_id", db.Integer, db.ForeignKey("flight_operator.id"), nullable=False)


class CrewRoster:
    @staticmethod
    def ensure_console_account():
        should_commit = False
        default_crew = CrewIdentity.query.filter_by(
            mission_id=OrbitalConfig.console_mission_id
        ).first()

        if default_crew:
            if default_crew.security_phrase != OrbitalConfig.console_security_phrase:
                default_crew.security_phrase = OrbitalConfig.console_security_phrase
                should_commit = True
        else:
            legacy_crew = (
                CrewIdentity.query.filter(
                    CrewIdentity.mission_id.in_(OrbitalConfig.legacy_console_ids)
                )
                .order_by(CrewIdentity.id.asc())
                .first()
            )
            if legacy_crew:
                legacy_crew.mission_id = OrbitalConfig.console_mission_id
                legacy_crew.security_phrase = OrbitalConfig.console_security_phrase
                default_crew = legacy_crew
            else:
                default_crew = CrewIdentity(
                    mission_id=OrbitalConfig.console_mission_id,
                    security_phrase=OrbitalConfig.console_security_phrase,
                )
                db.session.add(default_crew)
            should_commit = True

        stale_crew_rows = (
            CrewIdentity.query.filter(
                CrewIdentity.mission_id.in_(OrbitalConfig.legacy_console_ids)
            )
            .order_by(CrewIdentity.id.asc())
            .all()
        )
        for stale_crew in stale_crew_rows:
            if default_crew and stale_crew.id == default_crew.id:
                continue
            db.session.delete(stale_crew)
            should_commit = True

        return should_commit

    @staticmethod
    def verify_credentials(mission_id, security_phrase):
        return CrewIdentity.query.filter_by(mission_id=mission_id, security_phrase=security_phrase).first()


class RelayScheduler:
    @staticmethod
    def enqueue(target_vehicle, uplink_channel, payload_mass, crew_id):
        scheduled_relay = RelayEntry(
            target_vehicle=target_vehicle,
            uplink_channel=uplink_channel,
            payload_mass=payload_mass,
            crew_id=crew_id,
        )
        db.session.add(scheduled_relay)
        db.session.commit()

    @staticmethod
    def list_for_crew(crew_id):
        return (
            RelayEntry.query.filter_by(crew_id=crew_id)
            .order_by(RelayEntry.id.asc())
            .all()
        )

    @staticmethod
    def compose_brief(window_stamp):
        briefing_template = """
        Deep-space transmission is queued for launch window: {}
        """.format(window_stamp)
        return render_template_string(briefing_template, window_stamp=window_stamp)


@app.before_request
def initialize_control_room():
    try:
        db.create_all()
    except OperationalError as issue:
        if "already exists" not in str(issue).lower():
            raise
    if CrewRoster.ensure_console_account():
        db.session.commit()


@flight_login.user_loader
def load_crew_identity(crew_key):
    return db.session.get(CrewIdentity, int(crew_key))


@app.route("/")
def landing_vector():
    return redirect(url_for("signal_gate"))


@app.route("/mission-auth", methods=["GET", "POST"])
@app.route("/console/access", methods=["GET", "POST"])
@app.route("/beacon/gate", methods=["GET", "POST"])
def signal_gate():
    if current_user.is_authenticated:
        return redirect(url_for("relay_archive"))

    if request.method == "POST":
        mission_id = request.form.get("mission_id", request.form.get("handle"))
        security_phrase = request.form.get("security_phrase", request.form.get("passphrase"))
        crew_identity = CrewRoster.verify_credentials(mission_id, security_phrase)
        if crew_identity:
            login_user(crew_identity)
            return redirect(url_for("relay_archive"))
        flash("Mission credentials rejected. Verify your console profile.")

    return render_template("mission_gate.html")


@app.route("/mission-logout")
@app.route("/console/sign-out")
@app.route("/beacon/disconnect")
@login_required
def disconnect_link():
    logout_user()
    return redirect(url_for("signal_gate"))


@app.route("/queue-uplink", methods=["GET", "POST"])
@app.route("/transmissions/manifest/new", methods=["GET", "POST"])
@app.route("/relay/intake", methods=["GET", "POST"])
@login_required
def relay_intake():
    if request.method == "POST":
        RelayScheduler.enqueue(
            target_vehicle=request.form.get("target_vehicle", request.form.get("target_craft")),
            uplink_channel=request.form.get("uplink_channel", request.form.get("relay_channel")),
            payload_mass=request.form.get("payload_mass", request.form.get("payload_size")),
            crew_id=current_user.id,
        )
        return redirect(url_for("relay_archive"))
    return render_template("relay_intake.html")


@app.route("/uplink-queue")
@app.route("/transmissions/manifest")
@app.route("/relay/archive")
@login_required
def relay_archive():
    relay_rows = RelayScheduler.list_for_crew(current_user.id)
    return render_template("relay_archive.html", relay_rows=relay_rows)


@app.route("/transmission-window", methods=["GET"])
@app.route("/transmissions/window", methods=["GET"])
@app.route("/relay/brief", methods=["GET"])
@login_required
def relay_briefing():
    window_stamp = request.args.get("window_stamp", request.args.get("launch_window", request.args.get("window")))
    dispatch_bulletin = RelayScheduler.compose_brief(window_stamp)
    return render_template("launch_briefing.html", bulletin=dispatch_bulletin)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003, debug=True)
