from __future__ import annotations

from flask import Blueprint, render_template
from flask_login import current_user, login_required
from sqlalchemy.orm import joinedload

from app import db
from app.models import Client, Measurement

bp = Blueprint('main', __name__)


@bp.route('/')
@bp.route('/index')
@login_required
def index() -> str:
    """Render the practice dashboard with aggregated telemetry and recent measurements."""
    clients_count = (
        db.session.scalar(
            db.select(db.func.count(Client.id)).where(Client.user_id == current_user.id)
        )
        or 0
    )
    measurements_count = (
        db.session.scalar(
            db.select(db.func.count(Measurement.id))
            .join(Client, Measurement.client_id == Client.id)
            .where(Client.user_id == current_user.id)
        )
        or 0
    )

    recent_measurements = db.session.scalars(
        db.select(Measurement)
        .options(joinedload(Measurement.client))
        .join(Client, Measurement.client_id == Client.id)
        .where(Client.user_id == current_user.id)
        .order_by(Measurement.visit_date.desc())
        .limit(5)
    ).all()

    pending_payments = db.session.scalars(
        db.select(Measurement)
        .options(joinedload(Measurement.client))
        .join(Client, Measurement.client_id == Client.id)
        .where(
            Client.user_id == current_user.id,
            Measurement.remaining_amount > 0,
        )
        .order_by(Measurement.visit_date.desc())
    ).all()

    return render_template(
        'index.html',
        title='Dashboard',
        clients_count=clients_count,
        measurements_count=measurements_count,
        recent_measurements=recent_measurements,
        pending_payments=pending_payments,
    )
