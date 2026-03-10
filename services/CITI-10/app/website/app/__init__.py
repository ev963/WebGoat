from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix
from flask_session.sqlalchemy import SqlAlchemySessionInterface

from app.db import db
from app.models import ConsoleUser

import random
import string


app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

app.secret_key = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:thermostat_console@citi10-db/database'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {'isolation_level': 'READ UNCOMMITTED'}

db.init_app(app)
app.app_context().push()
db.create_all()

app.session_interface = SqlAlchemySessionInterface(app=app, client=db, table='mysessions')

operator = ConsoleUser.query.filter_by(username='username').first()
if not operator:
    operator = ConsoleUser(
        username='username',
        password='password',
        name='Jiwon',
        lastname='Kim',
        email='jiwon.kim@example.com',
        is_supervisor=False,
    )
    db.session.add(operator)
    db.session.commit()

supervisor = ConsoleUser.query.filter_by(username='supervisor').first()
if not supervisor:
    supervisor = ConsoleUser(
        username='supervisor',
        password=''.join(random.choices(string.ascii_uppercase + string.digits, k=100)),
        name='Supervisor',
        lastname='Desk',
        email='supervisor@example.com',
        is_supervisor=True,
    )
    db.session.add(supervisor)
    db.session.commit()

from app import routes
