from app import create_app, db
from app.models import User, Client, Measurement

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'User': User, 'Client': Client, 'Measurement': Measurement}

if __name__ == '__main__':
    app.run(debug=True)