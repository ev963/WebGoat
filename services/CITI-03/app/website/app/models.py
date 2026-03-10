from flask_sqlalchemy import SQLAlchemy

from app.db import db

class CustomerRecord(db.Model):
    __tablename__ = 'user'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column('username', db.String(50), unique=True, nullable=False)
    auth_pin = db.Column('password', db.String(50), nullable=False)
    first_name = db.Column('name', db.String(50), nullable=False)
    last_name = db.Column('lastname', db.String(50), nullable=False)
    contact_email = db.Column('email', db.String(100), nullable=False)
    account_balance = db.Column('loan_amount', db.Float, nullable=False)
    statement_cycle_months = db.Column('loan_term_months', db.Integer, nullable=False)
    avg_monthly_spend = db.Column('monthly_payment', db.Float, nullable=False)
    avatar_file = db.Column('image_profile_filename', db.String(100), nullable=False)
