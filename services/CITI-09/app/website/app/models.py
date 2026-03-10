from app.db import db


class ClimateOperator(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    lastname = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    target_temp_c = db.Column(db.Float, nullable=False)
    window_hours = db.Column(db.Integer, nullable=False)
    avg_power_draw = db.Column(db.Float, nullable=False)
