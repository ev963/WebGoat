from app.db import db


class HarborOperator(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    docked_units = db.Column(db.Integer, nullable=False)
    shift_units = db.Column(db.Integer, nullable=False)
    baseline_tonnage = db.Column(db.Float, nullable=False)

    @property
    def throughput_index(self):
        if self.docked_units == 0:
            return 0.0
        return round(self.baseline_tonnage / self.docked_units, 2)
