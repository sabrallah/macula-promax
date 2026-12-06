from __future__ import annotations

from datetime import datetime, timezone

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from app import db, login


def _utc_now() -> datetime:
    """Return current timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True, nullable=False)
    email = db.Column(db.String(120), index=True, unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    clients = db.relationship('Client', backref='optometrist', lazy='dynamic')

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Client(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(20))
    profession = db.Column(db.String(100))
    gender = db.Column(db.Enum('male', 'female', 'kid'), nullable=False)
    birth_date = db.Column(db.Date)
    social_security = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=_utc_now, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, index=True)
    measurements = db.relationship('Measurement', backref='client', lazy='dynamic')

    def get_full_name(self) -> str:
        return f'{self.first_name} {self.last_name}'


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
    treatments = db.Column(db.JSON)  # Selected optical lens coatings stored as JSON list
    total_amount = db.Column(db.Float, nullable=False)
    advance_amount = db.Column(db.Float, default=0.0, nullable=False)
    remaining_amount = db.Column(db.Float, default=0.0, nullable=False)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime(timezone=True), default=_utc_now, nullable=False)
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=False, index=True)

    def _get_eye_fields(
        self, eye: str = 'right'
    ) -> tuple[float | None, float | None, int | None, float | None]:
        """Return (sph, cyl, axis, add) tuple for the requested eye."""
        if eye == 'right':
            return (
                self.right_eye_sph,
                self.right_eye_cyl,
                self.right_eye_axis,
                self.right_eye_add,
            )
        return (
            self.left_eye_sph,
            self.left_eye_cyl,
            self.left_eye_axis,
            self.left_eye_add,
        )

    def get_eye_prescription(self, eye: str = 'right') -> str:
        """Format spherical/cylindrical/axis/addition values for one eye."""
        sph, cyl, axis, add = self._get_eye_fields(eye)

        prescription: list[str] = []
        if sph is not None:
            prescription.append(f'SPH: {sph}')
        if cyl is not None:
            prescription.append(f'CYL: {cyl}')
        if axis is not None:
            prescription.append(f'AXIS: {axis}')
        if add is not None:
            prescription.append(f'ADD: {add}')

        return ' / '.join(prescription) if prescription else 'No prescription'

    def get_compact_rx(self, eye: str = 'right') -> str | None:
        """Return a compact single-line summary like '-1.25 / -0.5 × 135° (+1.5)', or None."""
        sph, cyl, axis, add = self._get_eye_fields(eye)
        if all(value is None for value in (sph, cyl, axis, add)):
            return None
        sph_part = f'{sph}' if sph is not None else '—'
        cyl_part = f'{cyl}' if cyl is not None else '0'
        axis_part = f'{axis}' if axis is not None else '0'
        summary = f'{sph_part} / {cyl_part} × {axis_part}°'
        if add is not None:
            summary += f' (+{add})'
        return summary


@login.user_loader
def load_user(user_id: str) -> User | None:
    """Reload authenticated user from session ID using SQLAlchemy 2.0 Session.get."""
    try:
        parsed_id = int(user_id)
    except (TypeError, ValueError):
        return None
    return db.session.get(User, parsed_id)
