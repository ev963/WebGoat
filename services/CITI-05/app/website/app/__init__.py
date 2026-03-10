from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix
from app.db import db
from app.models import HarborOperator


app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

app.secret_key = 'your_secret_key'  # Change this to a secure secret key

# MySQL configurations
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:harbor_matrix@citi05-db/database'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Create the database tables
db.init_app(app)
app.app_context().push()
db.create_all()

default_username = 'username'
default_password = 'password'

seed_operator = HarborOperator.query.filter_by(username=default_username).first()
should_commit = False

if seed_operator:
    if seed_operator.password != default_password:
        seed_operator.password = default_password
        should_commit = True
else:
    legacy_operator = (
        HarborOperator.query.filter_by(username='test')
        .order_by(HarborOperator.id.asc())
        .first()
    )
    if legacy_operator:
        legacy_operator.username = default_username
        legacy_operator.password = default_password
        seed_operator = legacy_operator
    else:
        seed_operator = HarborOperator(
            username=default_username,
            password=default_password,
            first_name='Minseo',
            last_name='Kim',
            email='minseo.kim@example.com',
            docked_units=45,
            shift_units=15,
            baseline_tonnage=154.35
        )
        db.session.add(seed_operator)
    should_commit = True

stale_test_accounts = (
    HarborOperator.query.filter_by(username='test')
    .order_by(HarborOperator.id.asc())
    .all()
)
for stale_account in stale_test_accounts:
    if seed_operator and stale_account.id == seed_operator.id:
        continue
    db.session.delete(stale_account)
    should_commit = True

if should_commit:
    db.session.commit()

# Include routes
from app import routes
