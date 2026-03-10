import random
import string

from flask import Flask
from flask_session.sqlalchemy import SqlAlchemySessionInterface
from werkzeug.middleware.proxy_fix import ProxyFix

from app.db import db
from app.models import User


app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)
app.secret_key = "your_secret_key"

app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:printer_console@db/database"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"isolation_level": "READ UNCOMMITTED"}

db.init_app(app)
app.app_context().push()
db.create_all()

app.session_interface = SqlAlchemySessionInterface(app=app, client=db, table="mysessions")

default_username = "username"
default_password = "password"

default_operator = User.query.filter_by(username=default_username).first()
should_commit = False

if default_operator:
    if default_operator.password != default_password:
        default_operator.password = default_password
        should_commit = True
else:
    legacy_operator = (
        User.query.filter_by(username="test")
        .order_by(User.id.asc())
        .first()
    )
    if legacy_operator:
        legacy_operator.username = default_username
        legacy_operator.password = default_password
        default_operator = legacy_operator
    else:
        default_operator = User(
            username=default_username,
            password=default_password,
            name="Minseo",
            lastname="Park",
            email="minseo.park@example.com",
            is_admin=False,
        )
        db.session.add(default_operator)
    should_commit = True

stale_test_accounts = (
    User.query.filter_by(username="test")
    .order_by(User.id.asc())
    .all()
)
for stale_account in stale_test_accounts:
    if default_operator and stale_account.id == default_operator.id:
        continue
    db.session.delete(stale_account)
    should_commit = True

privileged_operator = User.query.filter_by(username="admin").first()
if not privileged_operator:
    privileged_operator = User(
        username="admin",
        password="".join(random.choices(string.ascii_uppercase + string.digits, k=100)),
        name="Operations",
        lastname="Lead",
        email="ops-lead@example.com",
        is_admin=True,
    )
    db.session.add(privileged_operator)
    should_commit = True

if should_commit:
    db.session.commit()

from app import routes
