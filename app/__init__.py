from flask import Flask
from .extensions import db
from .routes import bp
from .models import Location, Medicine, User
import os


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config['SECRET_KEY'] = 'change-this-secret-key'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'clinic.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)
    app.register_blueprint(bp)

    with app.app_context():
        db.create_all()
        seed_data()

    return app


def seed_data():
    if not Location.query.first():
        db.session.add_all([
            Location(name='台南據點', address='台南市示意地址'),
            Location(name='高雄據點', address='高雄市示意地址'),
        ])
    if not Medicine.query.first():
        db.session.add_all([
            Medicine(name='葛根湯', unit='包', stock_qty=120, alert_qty=20),
            Medicine(name='銀翹散', unit='包', stock_qty=80, alert_qty=15),
            Medicine(name='酸痛藥布', unit='片', stock_qty=200, alert_qty=30),
        ])
    if not User.query.first():
        db.session.add_all([
            User(username='admin', role='管理員'),
            User(username='triage', role='初診組'),
            User(username='followup', role='複診組'),
            User(username='pharmacy', role='藥局組'),
            User(username='acupuncture', role='針灸組'),
        ])
    db.session.commit()
