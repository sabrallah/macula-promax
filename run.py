from __future__ import annotations

import os
from typing import Any

from app import create_app, db
from app.models import Client, Measurement, User

app = create_app()


@app.shell_context_processor
def make_shell_context() -> dict[str, Any]:
    """Expose core models to `flask shell`."""
    return {'db': db, 'User': User, 'Client': Client, 'Measurement': Measurement}


if __name__ == '__main__':
    debug_enabled = os.environ.get('FLASK_DEBUG', '1') == '1'
    app.run(debug=debug_enabled)
