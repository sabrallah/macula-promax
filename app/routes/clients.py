from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Client, Measurement
from app.forms import ClientForm, MeasurementForm
from datetime import datetime

bp = Blueprint('clients', __name__, url_prefix='/clients')

@bp.route('/')
@login_required
def index():
    clients = Client.query.filter_by(user_id=current_user.id).all()
    return render_template('clients/list.html', title='Clients', clients=clients)

@bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    form = ClientForm()
    if form.validate_on_submit():
        client = Client(
            first_name=form.first_name.data,
            last_name=form.last_name.data,
            phone_number=form.phone_number.data,
            profession=form.profession.data,
            gender=form.gender.data,
            birth_date=form.birth_date.data,
            social_security=form.social_security.data,
            user_id=current_user.id
        )
        db.session.add(client)
        db.session.commit()
        flash('Client added successfully!', 'success')
        return redirect(url_for('clients.index'))
    return render_template('clients/form.html', title='Add Client', form=form)

@bp.route('/<int:id>')
@login_required
def view(id):
    client = Client.query.get_or_404(id)
    measurements = client.measurements.order_by(Measurement.visit_date.desc()).all()
    return render_template('clients/view.html', client=client, measurements=measurements)

@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    client = Client.query.get_or_404(id)
    form = ClientForm(obj=client)
    if form.validate_on_submit():
        client.first_name = form.first_name.data
        client.last_name = form.last_name.data
        client.phone_number = form.phone_number.data
        client.profession = form.profession.data
        client.gender = form.gender.data
        client.birth_date = form.birth_date.data
        client.social_security = form.social_security.data
        db.session.commit()
        flash('Client updated successfully!', 'success')
        return redirect(url_for('clients.view', id=client.id))
    return render_template('clients/form.html', title='Edit Client', form=form, client=client)

@bp.route('/<int:id>/add-measurement', methods=['GET', 'POST'])
@login_required
def add_measurement(id):
    client = Client.query.get_or_404(id)
    form = MeasurementForm()
    if form.validate_on_submit():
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
            treatments=form.treatments.data,
            total_amount=form.total_amount.data,
            advance_amount=form.advance_amount.data or 0,
            remaining_amount=form.remaining_amount.data or form.total_amount.data,
            notes=form.notes.data,
            client_id=client.id
        )
        db.session.add(measurement)
        db.session.commit()
        flash('Measurement added successfully!', 'success')
        return redirect(url_for('clients.view', id=client.id))
    return render_template('measurements/form.html', title='Add Measurement', form=form, client=client)

@bp.route('/<int:client_id>/delete-measurement/<int:measurement_id>', methods=['POST'])
@login_required
def delete_measurement(client_id, measurement_id):
    measurement = Measurement.query.get_or_404(measurement_id)
    if measurement.client_id != client_id:
        abort(404)
    db.session.delete(measurement)
    db.session.commit()
    flash('Measurement deleted successfully!', 'success')
    return redirect(url_for('clients.view', id=client_id))