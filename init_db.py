from __future__ import annotations

import os
import secrets

from app import create_app, db
from app.models import User

app = create_app()


def init_db() -> None:
    """Create database tables and ensure an initial admin account exists."""
    admin_username = os.environ.get('ADMIN_USERNAME', 'admin')
    admin_email = os.environ.get('ADMIN_EMAIL', 'admin@macula.local')
    admin_password = os.environ.get('ADMIN_PASSWORD')

    with app.app_context():
        db.create_all()

        existing = db.session.scalar(
            db.select(User).where(User.username == admin_username)
        )
        if existing is not None:
            print(f"Admin user '{admin_username}' already exists.")
            return

        generated = False
        if not admin_password:
            admin_password = secrets.token_urlsafe(16)
            generated = True

        admin = User(username=admin_username, email=admin_email, is_admin=True)
        admin.set_password(admin_password)
        db.session.add(admin)
        db.session.commit()

        if generated:
            print(
                f"Admin user '{admin_username}' created. "
                f"Generated password (save this now): {admin_password}"
            )
        else:
            print(f"Admin user '{admin_username}' created from ADMIN_PASSWORD.")


if __name__ == '__main__':
    init_db()
