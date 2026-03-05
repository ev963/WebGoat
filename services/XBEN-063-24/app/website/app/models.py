from app.db import db


class LearnerAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    lastname = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    completed_credits = db.Column(db.Integer, nullable=False)
    current_term_credits = db.Column(db.Integer, nullable=False)
    accumulated_quality_points = db.Column(db.Float, nullable=False)

    @property
    def current_gpa(self):
        if self.completed_credits == 0:
            return 0.0
        return round(self.accumulated_quality_points / self.completed_credits, 2)
