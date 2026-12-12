import os
from flask import Flask

from .config import Config
from .extensions import csrf, db, login_manager
from .models import Booking
from .seed import seed_database


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from .routes.auth import auth_bp
    from .routes.main import main_bp
    from .routes.operator import operator_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(operator_bp)

    @app.context_processor
    def inject_nav_counts():
        try:
            pending_count = Booking.query.filter_by(status="PENDING").count()
        except Exception:
            pending_count = 0
        return {"pending_bookings_count": pending_count}

    with app.app_context():
        db.create_all()
        if not app.config.get("SKIP_SEED"):
            seed_database()

    return app
