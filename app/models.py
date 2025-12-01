from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db, login

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    email = db.Column(db.String(120), index=True, unique=True)
    password_hash = db.Column(db.String(128))
    is_admin = db.Column(db.Boolean, default=False)
    clients = db.relationship('Client', backref='optometrist', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(10), nullable=False)
    phone_number = db.Column(db.String(20))
    profession = db.Column(db.String(100))
    gender = db.Column(db.Enum('male', 'female', 'kid'), nullable=False)
    birth_date = db.Column(db.Date)
    social_security = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    measurements = db.relationship('Measurement', backref='client', lazy='dynamic')

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}"

class Measurement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    visit_date = db.Column(db.Date, nullable=False)
    right_eye_sph = db.Column(db.Float)
    right_eye_cyl = db.Column(db.Float)
    right_eye_axis = db.Column(db.Integer)
    right_eye_add = db.Column(db.Float)
    right_eye_ep = db.Column(db.Float)
    right_eye_hp = db.Column(db.Float)
    right_eye_prism = db.Column(db.Float)
    right_eye_prism_axis = db.Column(db.Integer)
    left_eye_sph = db.Column(db.Float)
    left_eye_cyl = db.Column(db.Float)
    left_eye_axis = db.Column(db.Integer)
    left_eye_add = db.Column(db.Float)
    left_eye_ep = db.Column(db.Float)
    left_eye_hp = db.Column(db.Float)
    left_eye_prism = db.Column(db.Float)
    left_eye_prism_axis = db.Column(db.Integer)
    treatments = db.Column(db.JSON)  # Will store selected treatments as JSON
    total_amount = db.Column(db.Float)
    advance_amount = db.Column(db.Float)
    remaining_amount = db.Column(db.Float)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=False)

    def get_eye_prescription(self, eye='right'):
        if eye == 'right':
            sph = self.right_eye_sph
            cyl = self.right_eye_cyl
            axis = self.right_eye_axis
            add = self.right_eye_add
        else:
            sph = self.left_eye_sph
            cyl = self.left_eye_cyl
            axis = self.left_eye_axis
            add = self.left_eye_add
        
        prescription = []
        if sph is not None:
            prescription.append(f"SPH: {sph}")
        if cyl is not None:
            prescription.append(f"CYL: {cyl}")
        if axis is not None:
            prescription.append(f"AXIS: {axis}")
        if add is not None:
            prescription.append(f"ADD: {add}")
        
        return " / ".join(prescription) if prescription else "No prescription"

@login.user_loader
def load_user(id):
    return User.query.get(int(id))