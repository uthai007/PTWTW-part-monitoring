import os

from flask import Flask
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object("config.Config")
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"
    csrf.init_app(app)

    from app.models import User

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    from app.auth import bp as auth_bp
    from app.components import bp as components_bp
    from app.main import bp as main_bp
    from app.repair import bp as repair_bp
    from app.stock import bp as stock_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(stock_bp)
    app.register_blueprint(repair_bp)
    app.register_blueprint(components_bp)

    with app.app_context():
        db.create_all()
        _ensure_default_admin()

    return app


def _ensure_default_admin():
    from werkzeug.security import generate_password_hash

    from app.models import User

    if User.query.count() == 0:
        admin = User(
            username="admin",
            display_name="Administrator",
            is_admin=True,
            password_hash=generate_password_hash("changeme123"),
        )
        db.session.add(admin)
        db.session.commit()
