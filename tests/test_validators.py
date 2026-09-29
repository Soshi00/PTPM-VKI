"""Модульные тесты для лабораторной работы №1 (вариант 2).

Запуск: python -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from lab1.masking import mask_login, mask_password
from lab1.validators import LoginValidator, PasswordValidator, RegistrationValidator


class TestLoginValidator(unittest.TestCase):
    def setUp(self):
        self.validator = LoginValidator()

    def test_valid_nickname(self):
        self.assertTrue(self.validator.validate("ivan_petrov").is_valid)

    def test_valid_phone(self):
        self.assertTrue(self.validator.validate("+7-999-123-4567").is_valid)

    def test_valid_email(self):
        self.assertTrue(self.validator.validate("ivan@mail.ru").is_valid)

    def test_empty_login(self):
        result = self.validator.validate("")
        self.assertFalse(result.is_valid)
        self.assertEqual(result.reason, "login_empty")

    def test_too_short(self):
        self.assertEqual(self.validator.validate("abc").reason, "login_too_short")

    def test_forbidden_symbols(self):
        self.assertEqual(self.validator.validate("ivan petrov").reason, "login_forbidden_symbols")

    def test_cyrillic_rejected(self):
        self.assertFalse(self.validator.validate("иван_петров").is_valid)

    def test_blacklist(self):
        self.assertEqual(self.validator.validate("admin").reason, "login_blacklist")

    def test_blacklist_case_insensitive(self):
        self.assertEqual(self.validator.validate("ADMIN").reason, "login_blacklist")

    def test_result_is_pair(self):
        is_valid, message = self.validator.validate("ivan_petrov")
        self.assertTrue(is_valid)
        self.assertEqual(message, "")

    def test_blacklist_ignores_phone(self):
        self.assertTrue(self.validator.validate("+7-999-123-4567").is_valid)


class TestPasswordValidator(unittest.TestCase):
    def setUp(self):
        self.validator = PasswordValidator()

    def test_valid(self):
        self.assertTrue(self.validator.validate("Passw0rd!1").is_valid)

    def test_valid_with_cyrillic(self):
        self.assertTrue(self.validator.validate("Пароль1!").is_valid)

    def test_empty(self):
        self.assertEqual(self.validator.validate("").reason, "password_empty")

    def test_too_short(self):
        self.assertEqual(self.validator.validate("Pw0!1").reason, "password_too_short")

    def test_forbidden_symbols(self):
        self.assertEqual(self.validator.validate("Pass 0rd!1").reason, "password_forbidden_symbols")

    def test_no_upper(self):
        self.assertEqual(self.validator.validate("passw0rd!1").reason, "password_no_upper")

    def test_no_lower(self):
        self.assertEqual(self.validator.validate("PASSW0RD!1").reason, "password_no_lower")

    def test_no_digit(self):
        self.assertEqual(self.validator.validate("Password!x").reason, "password_no_digit")

    def test_no_special(self):
        self.assertEqual(self.validator.validate("Passw0rd1").reason, "password_no_special")


class TestRegistrationValidator(unittest.TestCase):
    def setUp(self):
        self.validator = RegistrationValidator()

    def test_success(self):
        is_valid, message = self.validator.validate("ivan_petrov", "Passw0rd!1", "Passw0rd!1")
        self.assertTrue(is_valid)
        self.assertEqual(message, "")

    def test_empty_confirm(self):
        self.assertEqual(
            self.validator.validate("ivan_petrov", "Passw0rd!1", "").reason,
            "confirm_empty",
        )

    def test_mismatch(self):
        result = self.validator.validate("ivan_petrov", "Passw0rd!1", "Passw0rd!2")
        self.assertFalse(result.is_valid)
        self.assertEqual(result.reason, "confirm_mismatch")

    def test_login_checked_first(self):
        result = self.validator.validate("admin", "bad", "bad")
        self.assertEqual(result.reason, "login_blacklist")

    def test_password_checked_second(self):
        result = self.validator.validate("ivan_petrov", "bad", "bad")
        self.assertEqual(result.reason, "password_too_short")

    def test_none_inputs_do_not_crash(self):
        result = self.validator.validate(None, None, None)
        self.assertFalse(result.is_valid)
        self.assertEqual(result.reason, "login_empty")

    def test_at_least_ten_distinct_reasons(self):
        from lab1.validators import VALIDATION_REASONS

        self.assertGreaterEqual(len(VALIDATION_REASONS), 10)

    def test_all_reasons_reachable(self):
        cases = [
            ("", "Passw0rd!1", "Passw0rd!1"),
            ("abc", "Passw0rd!1", "Passw0rd!1"),
            ("ivan petrov", "Passw0rd!1", "Passw0rd!1"),
            ("admin", "Passw0rd!1", "Passw0rd!1"),
            ("ivan_petrov", "", ""),
            ("ivan_petrov", "Pw0!1", "Pw0!1"),
            ("ivan_petrov", "Pass 0rd!1", "Pass 0rd!1"),
            ("ivan_petrov", "passw0rd!1", "passw0rd!1"),
            ("ivan_petrov", "PASSW0RD!1", "PASSW0RD!1"),
            ("ivan_petrov", "Password!x", "Password!x"),
            ("ivan_petrov", "Passw0rd1", "Passw0rd1"),
            ("ivan_petrov", "Passw0rd!1", ""),
            ("ivan_petrov", "Passw0rd!1", "Passw0rd!2"),
        ]
        reasons = {self.validator.validate(*case).reason for case in cases}
        self.assertEqual(len(reasons), len(cases))


class TestMasking(unittest.TestCase):
    def test_same_password_same_mask(self):
        self.assertEqual(mask_password("Passw0rd!1"), mask_password("Passw0rd!1"))

    def test_different_password_different_mask(self):
        self.assertNotEqual(mask_password("Passw0rd!1"), mask_password("Passw0rd!2"))

    def test_password_not_leaked(self):
        self.assertNotIn("Passw0rd!1", mask_password("Passw0rd!1"))

    def test_login_masked(self):
        self.assertNotIn("ivan_petrov", mask_login("ivan_petrov"))

    def test_empty_and_none(self):
        self.assertEqual(mask_password(""), "<empty>")
        self.assertEqual(mask_password(None), "<None>")


if __name__ == "__main__":
    unittest.main(verbosity=2)
