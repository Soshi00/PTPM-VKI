"""Валидаторы логина, пароля и регистрации пользователя (вариант 2)."""

import re
from typing import NamedTuple, Optional

from lab1.blacklist import BLACKLIST_LOGINS

PHONE_PATTERN = re.compile(r"^\+\d{1,3}-\d{3}-\d{3}-\d{4}$")
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$")
NICKNAME_PATTERN = re.compile(r"^[A-Za-z0-9_]+$")

MIN_LOGIN_LENGTH = 5
MIN_PASSWORD_LENGTH = 7

SPECIAL_SYMBOLS = set("!@#$%^&*()-_=+[]{};:,.<>?/|~`'\"\\")

UPPER_LETTERS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
LOWER_LETTERS = set("abcdefghijklmnopqrstuvwxyz")
CYRILLIC_UPPER = set("АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ")
CYRILLIC_LOWER = set("абвгдеёжзийклмнопрстуфхцчшщъыьэюя")

DIGITS = set("0123456789")

ALL_UPPER = UPPER_LETTERS | CYRILLIC_UPPER
ALL_LOWER = LOWER_LETTERS | CYRILLIC_LOWER
ALL_LETTERS = ALL_UPPER | ALL_LOWER
ALLOWED_PASSWORD_SYMBOLS = ALL_LETTERS | DIGITS | SPECIAL_SYMBOLS

LOGIN_REASONS = {
    "empty": "Логин не может быть пустым",
    "format": "Логин не соответствует ни одному допустимому формату "
              "(телефон +x-xxx-xxx-xxxx, email или строка)",
    "too_short": f"Логин должен содержать минимум {MIN_LOGIN_LENGTH} символов",
    "forbidden_symbols": "Логин может содержать только латинские буквы, цифры и знак подчеркивания",
    "blacklist": "Логин находится в запрещенном списке",
}

PASSWORD_REASONS = {
    "empty": "Пароль не может быть пустым",
    "too_short": f"Пароль должен содержать минимум {MIN_PASSWORD_LENGTH} символов",
    "forbidden_symbols": "Пароль может содержать только буквы, цифры и спецсимволы",
    "no_upper": "Пароль должен содержать минимум одну букву в верхнем регистре",
    "no_lower": "Пароль должен содержать минимум одну букву в нижнем регистре",
    "no_digit": "Пароль должен содержать минимум одну цифру",
    "no_special": "Пароль должен содержать минимум один спецсимвол",
}

CONFIRM_REASONS = {
    "empty": "Подтверждение пароля не может быть пустым",
    "mismatch": "Пароль и подтверждение пароля не совпадают",
}

VALIDATION_REASONS = dict(LOGIN_REASONS)
VALIDATION_REASONS.update(PASSWORD_REASONS)
VALIDATION_REASONS.update(CONFIRM_REASONS)


class ValidationResult(NamedTuple):
    """Результат валидации: (True, '') либо (False, причина ошибки)."""

    is_valid: bool
    message: str
    reason: Optional[str] = None

    def __iter__(self):
        return iter((self.is_valid, self.message))

    def __getitem__(self, item):
        return (self.is_valid, self.message)[item]

    def __len__(self) -> int:
        return 2


def _result(is_valid: bool, message: str = "", reason: Optional[str] = None) -> ValidationResult:
    return ValidationResult(is_valid, message, reason)


class LoginValidator:
    """Проверяет логин: телефон, email либо строка-никнейм."""

    def __init__(self, blacklist: frozenset = BLACKLIST_LOGINS) -> None:
        self.blacklist = blacklist

    def validate(self, login) -> ValidationResult:
        if not isinstance(login, str) or not login.strip():
            return _result(False, LOGIN_REASONS["empty"], "login_empty")

        value = login.strip()

        if PHONE_PATTERN.match(value) or EMAIL_PATTERN.match(value):
            return self._check_blacklist(value)

        if len(value) < MIN_LOGIN_LENGTH:
            return _result(False, LOGIN_REASONS["too_short"], "login_too_short")

        if not NICKNAME_PATTERN.match(value):
            return _result(False, LOGIN_REASONS["forbidden_symbols"], "login_forbidden_symbols")

        return self._check_blacklist(value)

    def _check_blacklist(self, value: str) -> ValidationResult:
        if value.lower() in self.blacklist:
            return _result(False, LOGIN_REASONS["blacklist"], "login_blacklist")
        return _result(True, "", None)


class PasswordValidator:
    """Проверяет требования к паролю."""

    def validate(self, password) -> ValidationResult:
        if not isinstance(password, str) or not password:
            return _result(False, PASSWORD_REASONS["empty"], "password_empty")

        if len(password) < MIN_PASSWORD_LENGTH:
            return _result(False, PASSWORD_REASONS["too_short"], "password_too_short")

        if not set(password).issubset(ALLOWED_PASSWORD_SYMBOLS):
            return _result(False, PASSWORD_REASONS["forbidden_symbols"], "password_forbidden_symbols")

        if not set(password) & ALL_UPPER:
            return _result(False, PASSWORD_REASONS["no_upper"], "password_no_upper")

        if not set(password) & ALL_LOWER:
            return _result(False, PASSWORD_REASONS["no_lower"], "password_no_lower")

        if not set(password) & DIGITS:
            return _result(False, PASSWORD_REASONS["no_digit"], "password_no_digit")

        if not set(password) & SPECIAL_SYMBOLS:
            return _result(False, PASSWORD_REASONS["no_special"], "password_no_special")

        return _result(True, "", None)


class RegistrationValidator:
    """Комплексная проверка логина, пароля и подтверждения пароля."""

    def __init__(
        self,
        login_validator: Optional[LoginValidator] = None,
        password_validator: Optional[PasswordValidator] = None,
    ) -> None:
        self.login_validator = login_validator or LoginValidator()
        self.password_validator = password_validator or PasswordValidator()

    def validate(self, login, password, confirm_password) -> ValidationResult:
        login_check = self.login_validator.validate(login)
        if not login_check.is_valid:
            return login_check

        password_check = self.password_validator.validate(password)
        if not password_check.is_valid:
            return password_check

        if not isinstance(confirm_password, str) or not confirm_password:
            return _result(False, CONFIRM_REASONS["empty"], "confirm_empty")

        if password != confirm_password:
            return _result(False, CONFIRM_REASONS["mismatch"], "confirm_mismatch")

        return _result(True, "", None)
