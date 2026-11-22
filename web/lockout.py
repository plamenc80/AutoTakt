"""
Временно заключване след неуспешни опити за вход:
5 грешни пароли → профилът е заключен за 5 минути. Администраторът вижда заключването и може да го махне.
"""
from django.core.cache import cache

MAX_FAILED_LOGINS = 5
LOCKOUT_SECONDS = 5 * 60


def _key(email):
    return f"login-failures:{(email or '').strip().lower()}"


def is_locked_out(email):
    return cache.get(_key(email), 0) >= MAX_FAILED_LOGINS


def register_failure(email):
    cache.set(_key(email), cache.get(_key(email), 0) + 1, LOCKOUT_SECONDS)


def clear(email):
    cache.delete(_key(email))
