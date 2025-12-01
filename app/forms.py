from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, DateField, SelectField, FloatField, IntegerField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Optional
from app.models import User

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    password2 = PasswordField(
        'Repeat Password', validators=[DataRequired(), EqualTo('password')])
    is_admin = BooleanField('Is Admin')
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('Please use a different email address.')

class ClientForm(FlaskForm):
    first_name = StringField('First Name', validators=[DataRequired()])
    last_name = StringField('Last Name', validators=[DataRequired()])
    phone_number = StringField('Phone Number')
    profession = StringField('Profession')
    gender = SelectField('Gender', choices=[('male', 'Male'), ('female', 'Female'), ('kid', 'Kid')], 
                        validators=[DataRequired()])
    birth_date = DateField('Birth Date', format='%Y-%m-%d', validators=[Optional()])
    social_security = BooleanField('Has Social Security')
    submit = SubmitField('Save Client')

class MeasurementForm(FlaskForm):
    visit_date = DateField('Visit Date', format='%Y-%m-%d', validators=[DataRequired()])
    
    # Right Eye
    right_eye_sph = FloatField('SPH', validators=[Optional()])
    right_eye_cyl = FloatField('CYL', validators=[Optional()])
    right_eye_axis = IntegerField('AXIS', validators=[Optional()])
    right_eye_add = FloatField('ADD', validators=[Optional()])
    right_eye_ep = FloatField('EP', validators=[Optional()])
    right_eye_hp = FloatField('HP', validators=[Optional()])
    right_eye_prism = FloatField('Prism', validators=[Optional()])
    right_eye_prism_axis = IntegerField('Prism Axis', validators=[Optional()])
    
    # Left Eye
    left_eye_sph = FloatField('SPH', validators=[Optional()])
    left_eye_cyl = FloatField('CYL', validators=[Optional()])
    left_eye_axis = IntegerField('AXIS', validators=[Optional()])
    left_eye_add = FloatField('ADD', validators=[Optional()])
    left_eye_ep = FloatField('EP', validators=[Optional()])
    left_eye_hp = FloatField('HP', validators=[Optional()])
    left_eye_prism = FloatField('Prism', validators=[Optional()])
    left_eye_prism_axis = IntegerField('Prism Axis', validators=[Optional()])
    
    # Treatments
    treatments = SelectMultipleField('Treatments', choices=[
        ('white', 'White'),
        ('anti_blue_light', 'Anti Blue Light'),
        ('anti_reflexion', 'Anti-Reflexion'),
        ('mirrored', 'Mirrored'),
        ('transitions', 'Transitions'),
        ('uni_color', 'Uni-Color'),
        ('degraded', 'Degraded'),
        ('polarized', 'Polarized')
    ])
    
    total_amount = FloatField('Total Amount', validators=[DataRequired()])
    advance_amount = FloatField('Advance Amount', validators=[Optional()])
    remaining_amount = FloatField('Remaining Amount', validators=[Optional()])
    notes = TextAreaField('Notes')
    submit = SubmitField('Save Measurement')