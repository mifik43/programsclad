"""Explicit local rotation of a previously existing administrator's password."""
import argparse
import getpass
import sys
from runtime_security import strong_password


def main():
    parser = argparse.ArgumentParser(description='Rotate one existing administrator password; no account or role is created.')
    parser.add_argument('username')
    args = parser.parse_args()
    if not sys.stdin.isatty():
        raise SystemExit('Password rotation requires an interactive terminal.')
    password = getpass.getpass('New password: ')
    if password != getpass.getpass('Repeat password: '):
        raise SystemExit('Passwords do not match.')
    try:
        strong_password(password, args.username)
    except ValueError as exc:
        raise SystemExit(str(exc)) from None
    # Do NOT import app.py: its startup creates schema/accounts and starts a
    # scheduler. This CLI only opens an explicitly chosen existing database.
    import os
    from pathlib import Path
    from dotenv import load_dotenv
    from flask import Flask
    from sqlalchemy.engine import make_url
    from sqlalchemy.exc import SQLAlchemyError
    from models import db, User
    from runtime_security import require_secret_key
    project = Path(__file__).resolve().parent
    load_dotenv(project / '.env')
    uri = os.environ.get('DATABASE_URL')
    if not uri:
        raise SystemExit('Set DATABASE_URL explicitly to the existing database before rotation.')
    try:
        url = make_url(uri)
        if url.get_backend_name() == 'sqlite':
            if not url.database or url.database == ':memory:' or url.query:
                raise SystemExit('Choose the exact existing SQLite database file.')
            target = Path(url.database)
            if not target.is_absolute():
                target = project / 'instance' / target
            if not target.is_file():
                raise SystemExit('SQLite database does not exist; no changes made.')
        app = Flask(__name__, instance_path=str(project / 'instance'))
        app.config['SECRET_KEY'] = require_secret_key(os.environ.get('SECRET_KEY'))
        app.config['SQLALCHEMY_DATABASE_URI'] = uri
        app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        db.init_app(app)
        with app.app_context():
            admin = User.query.filter_by(username=args.username, role='admin').first()
            if admin is None:
                raise SystemExit('Existing administrator not found. No accounts changed.')
            admin.set_password(password)
            db.session.commit()
    except (ValueError, RuntimeError, SQLAlchemyError):
        raise SystemExit('Database or runtime configuration is invalid, or the update failed. No credentials were printed.') from None
    print('Administrator password changed; role unchanged.')


if __name__ == '__main__':
    main()
