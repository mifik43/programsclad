"""Initialize schema; never reset an existing account's password or role."""
from app import app, db
from models import User
from bootstrap import ensure_initial_admin


def main():
    with app.app_context():
        db.create_all()
        ensure_initial_admin(db, User)
    print('Database initialized. Existing users were not changed.')


if __name__ == '__main__':
    main()
