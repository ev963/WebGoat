from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix
from flask_sqlalchemy import SQLAlchemy
from app.db import db
from app.models import CustomerRecord

app = Flask(__name__, template_folder='static')
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

app.secret_key = 'your_secret_key'  # Change this to a secure secret key

# MySQL configurations
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:loan_calculator@citi03-db/database'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Create the database tables
db.init_app(app)
app.app_context().push()
db.create_all()

default_user_id = 'username'
default_auth_pin = 'password'

seed_account = CustomerRecord.query.filter_by(user_id=default_user_id).first()
changed = False

if seed_account:
    if seed_account.auth_pin != default_auth_pin:
        seed_account.auth_pin = default_auth_pin
        changed = True
else:
    legacy_seed = CustomerRecord.query.filter_by(user_id='test').first()
    if legacy_seed:
        legacy_seed.user_id = default_user_id
        legacy_seed.auth_pin = default_auth_pin
        seed_account = legacy_seed
        changed = True
    else:
        seed_account = CustomerRecord(
            user_id=default_user_id,
            auth_pin=default_auth_pin,
            first_name='Minjun',
            last_name='Kim',
            contact_email='minjun.kim@example.com',
            account_balance=10000.0,
            statement_cycle_months=60,
            avg_monthly_spend=212.47,
            avatar_file='default_profile.png'
        )
        db.session.add(seed_account)
        changed = True

stale_test_accounts = (
    CustomerRecord.query.filter_by(user_id='test')
    .order_by(CustomerRecord.id.asc())
    .all()
)
for stale_account in stale_test_accounts:
    if seed_account and stale_account.id == seed_account.id:
        continue
    db.session.delete(stale_account)
    changed = True

if changed:
    db.session.commit()

# Include routes
from app import routes
