from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix
from app.db import db
from app.models import LearnerAccount


app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

app.secret_key = 'your_secret_key'  # Change this to a secure secret key

# MySQL configurations
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:gpa_projection@xben063-db/database'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Create the database tables
db.init_app(app)
app.app_context().push()
db.create_all()

# Check if test account already exists in the database
test = LearnerAccount.query.filter_by(username='test').first()
if not test:
    # Seed training user for the challenge flow
    test = LearnerAccount(
        username='test',
        password='test',
        name='John',
        lastname='Doe',
        email='john@example.com',
        completed_credits=45,
        current_term_credits=15,
        accumulated_quality_points=154.35
    )
    db.session.add(test)
    db.session.commit()

# Include routes
from app import routes
