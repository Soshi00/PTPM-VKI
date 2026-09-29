"""Маскирование конфиденциальных данных перед записью в лог.

Маска детерминированная: одинаковый пароль всегда даёт одинаковую маску,
разные пароли — разные (используется короткий хэш от пароля).
В лог никогда не попадает сам пароль.
"""

import hashlib

_MASK_LENGTH = 12
_HASH_LENGTH = 8
_MASK_SYMBOL = "*"


def _hash_tail(value: str) -> str:
    digest = hashlib.sha256(value.encode("utf-8")).hexdigest()
    return digest[:_HASH_LENGTH]


def _build_mask(value: str) -> str:
    stars = _MASK_SYMBOL * _MASK_LENGTH
    return f"{stars}{_hash_tail(value)}{stars}"


def mask_password(password: str) -> str:
    """Возвращает безопасную маску пароля для логирования."""
    if password is None:
        return "<None>"
    if password == "":
        return "<empty>"
    return _build_mask(password)


def mask_login(login: str) -> str:
    """Возвращает безопасную маску логина для логирования."""
    if login is None:
        return "<None>"
    if login == "":
        return "<empty>"
    return _build_mask(login)
