from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app import db
from app.models import Client, Measurement
from datetime import datetime, timedelta

bp = Blueprint('main', __name__)

@bp.route('/')
@bp.route('/index')
@login_required
def index():
    # Get counts for the dashboard
    clients_count = Client.query.filter_by(user_id=current_user.id).count()
    measurements_count = Measurement.query.join(Client).filter(Client.user_id == current_user.id).count()
    
    # Get recent measurements (last 5)
    recent_measurements = Measurement.query.join(Client)\
        .filter(Client.user_id == current_user.id)\
        .order_by(Measurement.visit_date.desc())\
        .limit(5)\
        .all()
    
    # Get pending payments (measurements with remaining amount > 0)
    pending_payments = Measurement.query.join(Client)\
        .filter(
            Client.user_id == current_user.id,
            Measurement.remaining_amount > 0
        )\
        .order_by(Measurement.visit_date.desc())\
        .all()
    
    return render_template(
        'index.html',
        title='Dashboard',
        clients_count=clients_count,
        measurements_count=measurements_count,
        recent_measurements=recent_measurements,
        pending_payments=pending_payments
    )