from __future__ import annotations

import re
import unittest

from app import create_app, db
from app.models import Client, Measurement, User, load_user
from config import Config


class TestConfig(Config):
    """Isolated in-memory configuration for automated tests."""

    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SECRET_KEY = 'test-only-ephemeral-key'


class CsrfTestConfig(TestConfig):
    """Isolated test configuration with CSRF protection enabled."""

    WTF_CSRF_ENABLED = True


class MaculaTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.app = create_app(TestConfig)
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()

    def tearDown(self) -> None:
        db.session.remove()
        db.drop_all()
        db.engine.dispose()
        self.ctx.pop()

    def _create_user(self, username: str, email: str, password: str = 'StrongPass123') -> User:
        user = User(username=username, email=email, is_admin=False)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        return user

    def _login(self, username: str, password: str = 'StrongPass123'):
        return self.client.post(
            '/login',
            data={'username': username, 'password': password},
            follow_redirects=False,
        )

    def test_unauthenticated_redirects_to_login(self) -> None:
        resp = self.client.get('/', follow_redirects=False)
        self.assertEqual(resp.status_code, 302)
        self.assertIn('/login', resp.location)

    def test_register_ignores_is_admin_and_enforces_password_length(self) -> None:
        bad = self.client.post(
            '/register',
            data={
                'username': 'optom1',
                'email': 'optom1@example.com',
                'password': 'short',
                'password2': 'short',
            },
        )
        self.assertEqual(bad.status_code, 200)
        self.assertIsNone(db.session.scalar(db.select(User).where(User.username == 'optom1')))

        ok = self.client.post(
            '/register',
            data={
                'username': 'optom1',
                'email': 'optom1@example.com',
                'password': 'StrongPassword1',
                'password2': 'StrongPassword1',
                'is_admin': 'y',
            },
            follow_redirects=False,
        )
        self.assertEqual(ok.status_code, 302)
        created = db.session.scalar(db.select(User).where(User.username == 'optom1'))
        self.assertIsNotNone(created)
        assert created is not None
        self.assertFalse(created.is_admin)

    def test_open_redirect_protection_and_safe_next_url(self) -> None:
        self._create_user('alice', 'alice@example.com')

        for malicious in (
            'https://evil.example/phish',
            '//evil.example/phish',
            '///evil.example/phish',
            '/\\evil.example/phish',
            ' /clients/',
            'javascript:alert(1)',
        ):
            resp = self.client.post(
                f'/login?next={malicious}',
                data={'username': 'alice', 'password': 'StrongPass123'},
                follow_redirects=False,
            )
            self.assertEqual(resp.status_code, 302)
            self.assertIn('/index', resp.location)
            self.client.get('/logout')

        safe_resp = self.client.post(
            '/login?next=/clients/',
            data={'username': 'alice', 'password': 'StrongPass123'},
            follow_redirects=False,
        )
        self.assertEqual(safe_resp.status_code, 302)
        self.assertTrue(safe_resp.location.endswith('/clients/'))

    def test_load_user_rejects_invalid_id(self) -> None:
        self.assertIsNone(load_user('not-an-int'))

    def test_idor_isolation_between_practitioners(self) -> None:
        alice = self._create_user('alice', 'alice@example.com')
        self._create_user('bob', 'bob@example.com')

        client_a = Client(
            first_name='Nadia',
            last_name='Benali',
            gender='female',
            user_id=alice.id,
        )
        db.session.add(client_a)
        db.session.commit()
        cid = client_a.id

        self._login('bob')
        self.assertEqual(self.client.get(f'/clients/{cid}').status_code, 404)
        self.assertEqual(self.client.get(f'/clients/{cid}/edit').status_code, 404)
        self.assertEqual(self.client.get(f'/clients/{cid}/add-measurement').status_code, 404)
        self.assertEqual(self.client.post(f'/clients/{cid}/delete-measurement/1').status_code, 404)

    def test_client_measurement_lifecycle_and_validation(self) -> None:
        self._create_user('alice', 'alice@example.com')
        self._login('alice')

        add_client = self.client.post(
            '/clients/add',
            data={
                'first_name': 'Youssef',
                'last_name': 'ElAmraniLongSurname',
                'phone_number': '0600000000',
                'profession': 'Engineer',
                'gender': 'male',
                'birth_date': '1990-04-10',
                'social_security': 'y',
            },
            follow_redirects=True,
        )
        self.assertEqual(add_client.status_code, 200)
        self.assertIn(b'Youssef ElAmraniLongSurname', add_client.data)

        # Validation failure: advance > total and axis > 180
        bad_rx = self.client.post(
            '/clients/1/add-measurement',
            data={
                'visit_date': '2026-12-06',
                'right_eye_axis': '220',
                'total_amount': '100',
                'advance_amount': '150',
            },
        )
        self.assertEqual(bad_rx.status_code, 200)
        self.assertEqual(db.session.scalar(db.select(db.func.count(Measurement.id))), 0)

        # Paid in full: remaining_amount must be 0.0 (not fallback to total_amount)
        ok_rx = self.client.post(
            '/clients/1/add-measurement',
            data={
                'visit_date': '2026-12-06',
                'right_eye_sph': '-1.25',
                'right_eye_cyl': '-0.50',
                'right_eye_axis': '135',
                'left_eye_sph': '-1.00',
                'left_eye_cyl': '-0.25',
                'left_eye_axis': '45',
                'treatments': ['anti_blue_light', 'polarized'],
                'total_amount': '220',
                'advance_amount': '220',
                'remaining_amount': '0.00',
                'notes': 'Settled in full',
            },
            follow_redirects=True,
        )
        self.assertEqual(ok_rx.status_code, 200)
        self.assertIn(b'Anti Blue Light', ok_rx.data)
        self.assertIn(b'Polarized', ok_rx.data)
        self.assertIn(b'220.00 DH', ok_rx.data)
        self.assertNotIn(b'$220.00', ok_rx.data)

        rx_form = self.client.get('/clients/1/add-measurement')
        self.assertEqual(rx_form.status_code, 200)
        self.assertIn(b'>DH</span>', rx_form.data)
        self.assertNotIn(b'>$</span>', rx_form.data)

        saved = db.session.get(Measurement, 1)
        self.assertIsNotNone(saved)
        assert saved is not None
        self.assertEqual(saved.remaining_amount, 0.0)
        self.assertEqual(saved.treatments, ['anti_blue_light', 'polarized'])

        # Dashboard renders cleanly with DH currency
        dash = self.client.get('/')
        self.assertEqual(dash.status_code, 200)
        self.assertIn(b'Youssef ElAmraniLongSurname', dash.data)
        self.assertIn(b'220.00 DH', dash.data)

        # Static assets & 404 page
        with self.client.get('/static/css/style.css') as css_resp:
            self.assertEqual(css_resp.status_code, 200)
        with self.client.get('/static/js/main.js') as js_resp:
            self.assertEqual(js_resp.status_code, 200)
        self.assertEqual(self.client.get('/does-not-exist').status_code, 404)

        # Delete measurement
        del_resp = self.client.post('/clients/1/delete-measurement/1', follow_redirects=True)
        self.assertEqual(del_resp.status_code, 200)
        self.assertEqual(db.session.scalar(db.select(db.func.count(Measurement.id))), 0)

    def test_edit_client_zero_axis_and_validation_errors(self) -> None:
        self._create_user('alice', 'alice@example.com')
        self._login('alice')

        self.client.post(
            '/clients/add',
            data={
                'first_name': 'Salma',
                'last_name': 'Idrissi',
                'phone_number': '0611223344',
                'profession': 'Optician',
                'gender': 'female',
            },
        )

        # Invalid phone length renders field error in HTML
        bad_edit = self.client.post(
            '/clients/1/edit',
            data={
                'first_name': 'Salma',
                'last_name': 'Idrissi',
                'phone_number': '0' * 25,
                'profession': 'Optician',
                'gender': 'female',
            },
        )
        self.assertEqual(bad_edit.status_code, 200)
        self.assertIn(b'Field cannot be longer than 20 characters.', bad_edit.data)

        # Valid edit succeeds
        ok_edit = self.client.post(
            '/clients/1/edit',
            data={
                'first_name': 'Salma',
                'last_name': 'ElIdrissi',
                'phone_number': '0699887766',
                'profession': 'Pharmacist',
                'gender': 'female',
            },
            follow_redirects=True,
        )
        self.assertEqual(ok_edit.status_code, 200)
        self.assertIn(b'Salma ElIdrissi', ok_edit.data)

        # Negative EP renders error feedback on measurement form
        bad_ep = self.client.post(
            '/clients/1/add-measurement',
            data={
                'visit_date': '2026-12-06',
                'right_eye_ep': '-1',
                'total_amount': '100',
            },
        )
        self.assertEqual(bad_ep.status_code, 200)
        self.assertIn(b'Number must be at least 0.', bad_ep.data)

        # Axis 0° and partial left-eye prescription (sph omitted) preserve 0 values
        ok_zero = self.client.post(
            '/clients/1/add-measurement',
            data={
                'visit_date': '2026-12-06',
                'right_eye_sph': '-0.50',
                'right_eye_cyl': '-0.25',
                'right_eye_axis': '0',
                'right_eye_prism': '0',
                'right_eye_prism_axis': '0',
                'left_eye_cyl': '-0.75',
                'left_eye_axis': '0',
                'total_amount': '350',
                'advance_amount': '100',
            },
            follow_redirects=True,
        )
        self.assertEqual(ok_zero.status_code, 200)
        self.assertIn(b'data-modal-axis="0"', ok_zero.data)
        self.assertNotIn(b'data-modal-axis="90"', ok_zero.data)
        self.assertIn('— / -0.75 × 0°'.encode('utf-8'), ok_zero.data)


class MaculaCsrfTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.app = create_app(CsrfTestConfig)
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()

    def tearDown(self) -> None:
        db.session.remove()
        db.drop_all()
        db.engine.dispose()
        self.ctx.pop()

    @staticmethod
    def _extract_csrf(html_bytes: bytes) -> str:
        match = re.search(
            rb'name="csrf_token"[^>]*value="([^"]+)"',
            html_bytes,
        )
        assert match is not None, 'csrf_token hidden input not found in response HTML'
        return match.group(1).decode('utf-8')

    def test_csrf_enforced_on_forms_and_delete_measurement(self) -> None:
        user = User(username='alice', email='alice@example.com', is_admin=False)
        user.set_password('StrongPass123')
        db.session.add(user)
        db.session.commit()

        login_page = self.client.get('/login')
        login_csrf = self._extract_csrf(login_page.data)
        login_resp = self.client.post(
            '/login',
            data={'csrf_token': login_csrf, 'username': 'alice', 'password': 'StrongPass123'},
            follow_redirects=False,
        )
        self.assertEqual(login_resp.status_code, 302)

        client_record = Client(
            first_name='Karim',
            last_name='Tazi',
            gender='male',
            user_id=user.id,
        )
        db.session.add(client_record)
        db.session.commit()

        # POST without CSRF token must be rejected with 400
        missing_csrf_add = self.client.post(
            f'/clients/{client_record.id}/add-measurement',
            data={'visit_date': '2026-12-06', 'total_amount': '150'},
        )
        self.assertEqual(missing_csrf_add.status_code, 400)

        rx_form = self.client.get(f'/clients/{client_record.id}/add-measurement')
        rx_csrf = self._extract_csrf(rx_form.data)
        ok_add = self.client.post(
            f'/clients/{client_record.id}/add-measurement',
            data={'csrf_token': rx_csrf, 'visit_date': '2026-12-06', 'total_amount': '150'},
            follow_redirects=False,
        )
        self.assertEqual(ok_add.status_code, 302)
        self.assertEqual(db.session.scalar(db.select(db.func.count(Measurement.id))), 1)

        # Delete without CSRF token must fail with 400 and preserve measurement
        bad_delete = self.client.post(f'/clients/{client_record.id}/delete-measurement/1')
        self.assertEqual(bad_delete.status_code, 400)
        self.assertEqual(db.session.scalar(db.select(db.func.count(Measurement.id))), 1)

        # Delete with rendered CSRF token from dossier page succeeds
        dossier = self.client.get(f'/clients/{client_record.id}')
        delete_csrf = self._extract_csrf(dossier.data)
        ok_delete = self.client.post(
            f'/clients/{client_record.id}/delete-measurement/1',
            data={'csrf_token': delete_csrf},
            follow_redirects=False,
        )
        self.assertEqual(ok_delete.status_code, 302)
        self.assertEqual(db.session.scalar(db.select(db.func.count(Measurement.id))), 0)


if __name__ == '__main__':
    unittest.main()
