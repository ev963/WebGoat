from flask import Flask
from app.db import db
from app.models import ClimateOperator

app = Flask(__name__)
app.secret_key = 'your_secret_key'

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:forecast_hub@citi09-db/database'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
app.app_context().push()
db.create_all()

seed_operator = ClimateOperator.query.filter_by(username='username').first()
if not seed_operator:
    seed_operator = ClimateOperator(
        username='username',
        password='password',
        name='Minseo',
        lastname='Park',
        email='minseo.park@example.com',
        target_temp_c=22.0,
        window_hours=48,
        avg_power_draw=1.85,
    )
    db.session.add(seed_operator)
    db.session.commit()

from app import routes
