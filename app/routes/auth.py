from __future__ import annotations

from urllib.parse import urlsplit

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.wrappers import Response

from app import db
from app.forms import LoginForm, RegistrationForm
from app.models import User

bp = Blueprint('auth', __name__)


def _is_safe_redirect_url(target: str | None) -> bool:
    """Ensure post-login redirect targets stay strictly on the local origin path."""
    if not target or target != target.strip() or '\\' in target:
        return False
    if any(ord(ch) < 32 for ch in target):
        return False
    if not target.startswith('/') or target.startswith('//'):
        return False
    parsed = urlsplit(target)
    return (
        parsed.scheme == ''
        and parsed.netloc == ''
        and parsed.path.startswith('/')
        and not parsed.path.startswith('//')
    )


@bp.route('/login', methods=['GET', 'POST'])
def login() -> str | Response:
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.scalar(db.select(User).where(User.username == form.username.data))
        if user is None or not user.check_password(form.password.data or ''):
            flash('Invalid username or password', 'danger')
            return redirect(url_for('auth.login'))

        login_user(user, remember=bool(form.remember_me.data))
        next_page = request.args.get('next')
        destination = next_page if _is_safe_redirect_url(next_page) else url_for('main.index')
        return redirect(destination)

    return render_template('auth/login.html', title='Sign In', form=form)


@bp.route('/logout')
def logout() -> Response:
    logout_user()
    return redirect(url_for('main.index'))


@bp.route('/register', methods=['GET', 'POST'])
def register() -> str | Response:
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data or '',
            email=form.email.data or '',
            is_admin=False,
        )
        user.set_password(form.password.data or '')
        db.session.add(user)
        try:
            db.session.commit()
        except SQLAlchemyError as exc:
            db.session.rollback()
            current_app.logger.exception('Failed to register user %s: %s', form.username.data, exc)
            flash('Registration could not be completed. Please try again.', 'danger')
            return render_template('auth/register.html', title='Register', form=form)

        flash('Congratulations, you are now a registered user!', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html', title='Register', form=form)
