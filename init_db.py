from app import create_app, db
from app.models import User

app = create_app()

def init_db():
    with app.app_context():
        # Create database tables
        db.create_all()
        
        # Create admin user if it doesn't exist
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(username='admin', email='elabdellaoui.hajar@gmail.com', is_admin=True)
            admin.set_password('admin123*$')
            db.session.add(admin)
            db.session.commit()
            print("Admin user created with username 'admin' and password 'admin123*$'")
        else:
            print("Admin user already exists")

if __name__ == '__main__':
    init_db()