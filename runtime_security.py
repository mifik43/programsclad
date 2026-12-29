"""Fail-closed runtime initialization; never log credentials."""
import os
import re


def require_secret_key(value):
    if not isinstance(value, str) or not 32 <= len(value) <= 4096 or value != value.strip() or len(set(value)) < 12:
        raise RuntimeError('Set SECRET_KEY to a generated random value of at least 32 characters.')
    lowered = value.casefold()
    if any(word in lowered for word in ('change-me', 'changeme', 'replace-me', 'your-secret', 'development-key', 'example-secret', 'default-secret')):
        raise RuntimeError('SECRET_KEY must not be a placeholder.')
    return value


def strong_password(password, username=''):
    if not isinstance(password, str) or not 16 <= len(password) <= 128 or not password.isprintable() or not password.strip() or len(set(password)) < 8:
        raise ValueError('Specify a unique password of 16–128 characters (not a predictable or repeated string).')
    lowered = password.casefold()
    if lowered == str(username).casefold() or any(word in lowered for word in ('change-me', 'changeme', 'replace-me', 'your-password', 'example-password', 'default-password')):
        raise ValueError('Password must not be a placeholder or the username.')
    return password


def required_admin_identity(*, email_required=False, username_default=None):
    username = os.environ.get('INITIAL_ADMIN_USERNAME', username_default or '').strip()
    if not re.fullmatch(r'[A-Za-z0-9_.-]{3,64}', username):
        raise ValueError('Set INITIAL_ADMIN_USERNAME (3–64 letters, digits, dot, underscore or hyphen).')
    email = os.environ.get('INITIAL_ADMIN_EMAIL', '').strip()
    if email_required and (len(email)>120 or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email)):
        raise ValueError('Set INITIAL_ADMIN_EMAIL to a valid account email.')
    password = strong_password(os.environ.get('INITIAL_ADMIN_PASSWORD'), username)
    return username, email, password
