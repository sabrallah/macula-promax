from __future__ import annotations

from datetime import datetime, timezone

from babel.numbers import format_currency
from flask import Flask, render_template
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

from config import Config

db = SQLAlchemy()
login = LoginManager()
login.login_view = 'auth.login'
csrf = CSRFProtect()


def create_app(config_class: type[Config] = Config) -> Flask:
    """Application factory creating and configuring the Flask instance."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login.init_app(app)
    csrf.init_app(app)

    from app.routes import auth, clients, main

    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(clients.bp)

    with app.app_context():
        db.create_all()

    @app.context_processor
    def inject_now() -> dict[str, datetime]:
        return {'now': datetime.now(timezone.utc)}

    @app.template_filter('currency')
    def format_currency_filter(amount: float | int | None) -> str:
        """Format monetary values in Moroccan Dirham (DH) via Babel."""
        value = 0.0 if amount is None else float(amount)
        code = str(app.config.get('CURRENCY_CODE', 'MAD'))
        symbol = str(app.config.get('CURRENCY_SYMBOL', 'DH')).replace("'", "''")
        locale = str(app.config.get('CURRENCY_LOCALE', 'en_US'))
        return format_currency(value, code, format=f"#,##0.00 '{symbol}'", locale=locale)

    @app.errorhandler(404)
    def not_found_error(error: Exception) -> tuple[str, int]:
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error: Exception) -> tuple[str, int]:
        app.logger.exception('Unhandled internal server error: %s', error)
        db.session.rollback()
        return render_template('errors/500.html'), 500

    return app


from app import models  # noqa: E402, F401
