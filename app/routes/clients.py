from __future__ import annotations

from flask import Blueprint, abort, current_app, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.wrappers import Response

from app import db
from app.forms import ClientForm, MeasurementForm
from app.models import Client, Measurement

bp = Blueprint('clients', __name__, url_prefix='/clients')


def _get_owned_client_or_404(client_id: int) -> Client:
    """Return client if it exists and belongs to the signed-in optometrist, else 404."""
    client = db.get_or_404(Client, client_id)
    if client.user_id != current_user.id:
        abort(404)
    return client


def _apply_client_form(client: Client, form: ClientForm) -> None:
    """Populate Client fields from a validated ClientForm instance."""
    client.first_name = form.first_name.data or ''
    client.last_name = form.last_name.data or ''
    client.phone_number = form.phone_number.data
    client.profession = form.profession.data
    client.gender = form.gender.data or 'male'
    client.birth_date = form.birth_date.data
    client.social_security = bool(form.social_security.data)


def _commit_session(error_message: str) -> bool:
    """Commit the current SQLAlchemy transaction, rolling back and logging on failure."""
    try:
        db.session.commit()
        return True
    except SQLAlchemyError as exc:
        db.session.rollback()
        current_app.logger.exception('%s: %s', error_message, exc)
        flash(error_message, 'danger')
        return False


@bp.route('/')
@login_required
def index() -> str:
    """List clients owned by the current practitioner with measurement counts (no N+1)."""
    clients_with_counts = db.session.execute(
        db.select(Client, db.func.count(Measurement.id))
        .outerjoin(Measurement, Client.id == Measurement.client_id)
        .where(Client.user_id == current_user.id)
        .group_by(Client.id)
        .order_by(Client.created_at.desc())
    ).all()
    return render_template(
        'clients/list.html',
        title='Clients',
        clients_with_counts=clients_with_counts,
    )


@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add() -> str | Response:
    form = ClientForm()
    if form.validate_on_submit():
        client = Client(user_id=current_user.id)
        _apply_client_form(client, form)
        db.session.add(client)
        if _commit_session('Unable to save client record.'):
            flash('Client added successfully!', 'success')
            return redirect(url_for('clients.index'))
    return render_template('clients/form.html', title='Add Client', form=form)


@bp.route('/<int:id>')
@login_required
def view(id: int) -> str:
    client = _get_owned_client_or_404(id)
    measurements = db.session.scalars(
        db.select(Measurement)
        .where(Measurement.client_id == client.id)
        .order_by(Measurement.visit_date.desc())
    ).all()
    return render_template('clients/view.html', client=client, measurements=measurements)


@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id: int) -> str | Response:
    client = _get_owned_client_or_404(id)
    form = ClientForm(obj=client)
    if form.validate_on_submit():
        _apply_client_form(client, form)
        if _commit_session('Unable to update client record.'):
            flash('Client updated successfully!', 'success')
            return redirect(url_for('clients.view', id=client.id))
    return render_template('clients/form.html', title='Edit Client', form=form, client=client)


@bp.route('/<int:id>/add-measurement', methods=['GET', 'POST'])
@login_required
def add_measurement(id: int) -> str | Response:
    client = _get_owned_client_or_404(id)
    form = MeasurementForm()
    if form.validate_on_submit():
        total_data = form.total_amount.data
        if total_data is None:
            abort(400)
        total = float(total_data)
        advance = float(form.advance_amount.data) if form.advance_amount.data is not None else 0.0
        remaining = round(max(0.0, total - advance), 2)

        measurement = Measurement(
            visit_date=form.visit_date.data,
            right_eye_sph=form.right_eye_sph.data,
            right_eye_cyl=form.right_eye_cyl.data,
            right_eye_axis=form.right_eye_axis.data,
            right_eye_add=form.right_eye_add.data,
            right_eye_ep=form.right_eye_ep.data,
            right_eye_hp=form.right_eye_hp.data,
            right_eye_prism=form.right_eye_prism.data,
            right_eye_prism_axis=form.right_eye_prism_axis.data,
            left_eye_sph=form.left_eye_sph.data,
            left_eye_cyl=form.left_eye_cyl.data,
            left_eye_axis=form.left_eye_axis.data,
            left_eye_add=form.left_eye_add.data,
            left_eye_ep=form.left_eye_ep.data,
            left_eye_hp=form.left_eye_hp.data,
            left_eye_prism=form.left_eye_prism.data,
            left_eye_prism_axis=form.left_eye_prism_axis.data,
            treatments=list(form.treatments.data or []),
            total_amount=total,
            advance_amount=advance,
            remaining_amount=remaining,
            notes=form.notes.data,
            client_id=client.id,
        )
        db.session.add(measurement)
        if _commit_session('Unable to save measurement.'):
            flash('Measurement added successfully!', 'success')
            return redirect(url_for('clients.view', id=client.id))
    return render_template('measurements/form.html', title='Add Measurement', form=form, client=client)


@bp.route('/<int:client_id>/delete-measurement/<int:measurement_id>', methods=['POST'])
@login_required
def delete_measurement(client_id: int, measurement_id: int) -> Response:
    client = _get_owned_client_or_404(client_id)
    measurement = db.get_or_404(Measurement, measurement_id)
    if measurement.client_id != client.id:
        abort(404)
    db.session.delete(measurement)
    if _commit_session('Unable to delete measurement.'):
        flash('Measurement deleted successfully!', 'success')
    return redirect(url_for('clients.view', id=client.id))
