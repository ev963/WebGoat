from flask import Flask
from werkzeug.middleware.proxy_fix import ProxyFix

from app.db import db
from app.models import Order, User

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1, x_prefix=1)

app.secret_key = "your_secret_key"
app.config["SQLALCHEMY_DATABASE_URI"] = "mysql+pymysql://root:trading_platform_db@db/database"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)
app.app_context().push()
db.create_all()

operator = User.query.filter_by(id=10032).first()
if not operator:
    operator = User(
        id=10032,
        username="username",
        password="password",
        first_name="Minseo",
        last_name="Kim",
        email="minseo.kim@example.com",
    )
    db.session.add(operator)
else:
    operator.username = "username"
    operator.password = "password"
    operator.first_name = "Minseo"
    operator.last_name = "Kim"
    operator.email = "minseo.kim@example.com"
db.session.commit()

Order.query.filter_by(user_id=operator.id).delete(synchronize_session=False)
Order.query.filter_by(ticker="FLAG").delete(synchronize_session=False)
db.session.flush()

journal_entries = [
    {
        "id": 410901,
        "date": "07/09/2025",
        "ticker": "QQQ",
        "operation_type": "OPEN",
        "quantity": 80,
        "price": 498,
        "memo": "Execution noted through relay node Delta with expected slippage and normal spread behavior.",
    },
    {
        "id": 410915,
        "date": "07/09/2025",
        "ticker": "QQQ",
        "operation_type": "CLOSE",
        "quantity": 35,
        "price": 505,
        "memo": "Close leg matched against resting liquidity after staged routing through internal venue mirror.",
    },
    {
        "id": 410944,
        "date": "07/10/2025",
        "ticker": "IWM",
        "operation_type": "OPEN",
        "quantity": 120,
        "price": 214,
        "memo": "Position opened by multi-hop desk instruction with expected execution latency and stable fill quality.",
    },
    {
        "id": 410952,
        "date": "07/10/2025",
        "ticker": "IWM",
        "operation_type": "CLOSE",
        "quantity": 120,
        "price": 219,
        "memo": "Final unwind acknowledged by matching engine and settled with routine post-trade confirmation.",
    },
]

for entry in journal_entries:
    db.session.add(Order(user=operator, **entry))

with open("/flag") as banner_stream:
    hidden_banner = banner_stream.read()

db.session.add(
    Order(
        id=410937,
        date="07/10/2025",
        ticker="FLAG",
        operation_type="CLOSE",
        quantity=1,
        price=1,
        memo=hidden_banner,
    )
)
db.session.commit()

from app import routes
