from __future__ import annotations

from flask_wtf import FlaskForm
from wtforms import (
    BooleanField,
    DateField,
    Field,
    FloatField,
    IntegerField,
    PasswordField,
    SelectChoice,
    SelectField,
    SelectMultipleField,
    StringField,
    SubmitField,
    TextAreaField,
    widgets,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    InputRequired,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)

from app import db
from app.models import User


class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(max=64)])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')


class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=8, max=128)])
    password2 = PasswordField(
        'Repeat Password',
        validators=[DataRequired(), EqualTo('password', message='Passwords must match.')],
    )
    submit = SubmitField('Register')

    def validate_username(self, username: Field) -> None:
        existing = db.session.scalar(db.select(User).where(User.username == username.data))
        if existing is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self, email: Field) -> None:
        existing = db.session.scalar(db.select(User).where(User.email == email.data))
        if existing is not None:
            raise ValidationError('Please use a different email address.')


class ClientForm(FlaskForm):
    first_name = StringField('First Name', validators=[DataRequired(), Length(max=100)])
    last_name = StringField('Last Name', validators=[DataRequired(), Length(max=100)])
    phone_number = StringField('Phone Number', validators=[Optional(), Length(max=20)])
    profession = StringField('Profession', validators=[Optional(), Length(max=100)])
    gender = SelectField(
        'Gender',
        choices=[
            SelectChoice('male', 'Male'),
            SelectChoice('female', 'Female'),
            SelectChoice('kid', 'Kid'),
        ],
        validators=[DataRequired()],
    )
    birth_date = DateField('Birth Date', format='%Y-%m-%d', validators=[Optional()])
    social_security = BooleanField('Has Social Security')
    submit = SubmitField('Save Client')


class MeasurementForm(FlaskForm):
    visit_date = DateField('Visit Date', format='%Y-%m-%d', validators=[DataRequired()])

    # Right Eye (OD)
    right_eye_sph = FloatField('SPH', validators=[Optional()])
    right_eye_cyl = FloatField('CYL', validators=[Optional()])
    right_eye_axis = IntegerField('AXIS', validators=[Optional(), NumberRange(min=0, max=180)])
    right_eye_add = FloatField('ADD', validators=[Optional()])
    right_eye_ep = FloatField('EP', validators=[Optional(), NumberRange(min=0)])
    right_eye_hp = FloatField('HP', validators=[Optional(), NumberRange(min=0)])
    right_eye_prism = FloatField('Prism', validators=[Optional(), NumberRange(min=0)])
    right_eye_prism_axis = IntegerField(
        'Prism Axis', validators=[Optional(), NumberRange(min=0, max=360)]
    )

    # Left Eye (OS)
    left_eye_sph = FloatField('SPH', validators=[Optional()])
    left_eye_cyl = FloatField('CYL', validators=[Optional()])
    left_eye_axis = IntegerField('AXIS', validators=[Optional(), NumberRange(min=0, max=180)])
    left_eye_add = FloatField('ADD', validators=[Optional()])
    left_eye_ep = FloatField('EP', validators=[Optional(), NumberRange(min=0)])
    left_eye_hp = FloatField('HP', validators=[Optional(), NumberRange(min=0)])
    left_eye_prism = FloatField('Prism', validators=[Optional(), NumberRange(min=0)])
    left_eye_prism_axis = IntegerField(
        'Prism Axis', validators=[Optional(), NumberRange(min=0, max=360)]
    )

    # Optical Treatments
    treatments = SelectMultipleField(
        'Treatments',
        choices=[
            SelectChoice('white', 'White'),
            SelectChoice('anti_blue_light', 'Anti Blue Light'),
            SelectChoice('anti_reflexion', 'Anti-Reflexion'),
            SelectChoice('mirrored', 'Mirrored'),
            SelectChoice('transitions', 'Transitions'),
            SelectChoice('uni_color', 'Uni-Color'),
            SelectChoice('degraded', 'Degraded'),
            SelectChoice('polarized', 'Polarized'),
        ],
        option_widget=widgets.CheckboxInput(),
        widget=widgets.ListWidget(prefix_label=False),
    )

    total_amount = FloatField('Total Amount', validators=[InputRequired(), NumberRange(min=0)])
    advance_amount = FloatField('Advance Amount', validators=[Optional(), NumberRange(min=0)])
    remaining_amount = FloatField('Remaining Amount', validators=[Optional(), NumberRange(min=0)])
    notes = TextAreaField('Notes', validators=[Optional(), Length(max=2000)])
    submit = SubmitField('Save Measurement')

    def validate_advance_amount(self, field: Field) -> None:
        if field.data is None or self.total_amount.data is None:
            return
        if field.data > self.total_amount.data:
            raise ValidationError('Advance amount cannot exceed total amount.')
