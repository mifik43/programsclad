"""Create the initial admin only on a completely empty account table."""
from sqlalchemy.exc import IntegrityError
from runtime_security import required_admin_identity


def ensure_initial_admin(db, User):
    if User.query.first() is not None:
        return False
    try:
        username, _, password = required_admin_identity(username_default='admin')
    except ValueError as exc:
        raise RuntimeError(str(exc)) from None
    admin = User(username=username, role='admin')
    admin.set_password(password)
    db.session.add(admin)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        if User.query.filter_by(username=username, role='admin').first() is not None:
            return False
        raise
    return True
