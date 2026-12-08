"""
Безопасность: хеширование паролей (ТЗ 5.10). JWT и CSRF добавятся на шаге 1.9.
Security: password hashing (spec 5.10). JWT and CSRF are added in step 1.9.
"""

from pwdlib import PasswordHash
from pwdlib.hashers.bcrypt import BcryptHasher

# bcrypt — алгоритм из ТЗ / bcrypt as required by the spec
password_hash = PasswordHash((BcryptHasher(),))


def hash_password(password: str) -> str:
    """Возвращает хеш пароля / Returns the password hash."""
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    """Проверяет пароль по хешу / Checks a password against its hash."""
    return password_hash.verify(password, hashed)