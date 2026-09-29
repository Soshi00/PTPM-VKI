"""Точка входа лабораторной работы №1 (вариант 2).

Запуск:
    python main.py            — демонстрация всех сценариев валидации
    python main.py --demo     — то же самое явно
    python main.py --login L --password P --confirm C  — единичная проверка
"""

import argparse
import logging
import sys

from lab1.logging_config import setup_logging
from lab1.masking import mask_login, mask_password
from lab1.validators import RegistrationValidator

DEMO_CASES = [
    ("Новый корректный пользователь", "ivan_petrov", "Passw0rd!1", "Passw0rd!1"),
    ("Логин в формате телефона", "+7-999-123-4567", "Passw0rd!1", "Passw0rd!1"),
    ("Логин в формате email", "ivan.petrov@mail.ru", "Passw0rd!1", "Passw0rd!1"),
    ("Пустой логин", "", "Passw0rd!1", "Passw0rd!1"),
    ("Логин короче 5 символов", "abc", "Passw0rd!1", "Passw0rd!1"),
    ("Логин с недопустимым символом", "ivan petrov", "Passw0rd!1", "Passw0rd!1"),
    ("Логин из черного списка", "admin", "Passw0rd!1", "Passw0rd!1"),
    ("Логин кириллицей", "иван_петров", "Passw0rd!1", "Passw0rd!1"),
    ("Пустой пароль", "ivan_petrov", "", ""),
    ("Пароль короче 7 символов", "ivan_petrov", "Pw0!1", "Pw0!1"),
    ("Пароль без верхнего регистра", "ivan_petrov", "passw0rd!1", "passw0rd!1"),
    ("Пароль без нижнего регистра", "ivan_petrov", "PASSW0RD!1", "PASSW0RD!1"),
    ("Пароль без цифры", "ivan_petrov", "Password!x", "Password!x"),
    ("Пароль без спецсимвола", "ivan_petrov", "Passw0rd1", "Passw0rd1"),
    ("Пароль с пробелом", "ivan_petrov", "Pass 0rd!1", "Pass 0rd!1"),
    ("Пустое подтверждение пароля", "ivan_petrov", "Passw0rd!1", ""),
    ("Пароли не совпадают", "ivan_petrov", "Passw0rd!1", "Passw0rd!2"),
    ("Нестроковые входные данные", None, None, None),
]


def run_validation(title: str, login, password, confirm_password, validator: RegistrationValidator) -> bool:
    logging.debug("Начало проверки сценария: %s", title)
    logging.debug(
        "Входные данные: login=%s, password=%s, confirm_password=%s",
        mask_login(login if isinstance(login, str) else ""),
        mask_password(password if isinstance(password, str) else ""),
        mask_password(confirm_password if isinstance(confirm_password, str) else ""),
    )

    try:
        result = validator.validate(login, password, confirm_password)
    except Exception:
        logging.exception("Непредвиденная ошибка при валидации сценария '%s'", title)
        return False

    if result.is_valid:
        logging.info(
            "УСПЕХ | Сценарий: '%s' | login=%s | результат: регистрация разрешена",
            title,
            mask_login(login if isinstance(login, str) else ""),
        )
        return True

    logging.error(
        "ОШИБКА | Сценарий: '%s' | login=%s | причина: %s (reason=%s)",
        title,
        mask_login(login if isinstance(login, str) else ""),
        result.message,
        result.reason,
    )
    return False


def run_demo(validator: RegistrationValidator) -> int:
    logging.info("Запуск демонстрации: %d сценариев", len(DEMO_CASES))
    success_count = 0

    for title, login, password, confirm_password in DEMO_CASES:
        if run_validation(title, login, password, confirm_password, validator):
            success_count += 1

    logging.info("Демонстрация завершена. Успешных сценариев: %d из %d", success_count, len(DEMO_CASES))
    return success_count


def run_single(args, validator: RegistrationValidator) -> int:
    run_validation("Единичная проверка из командной строки", args.login, args.password, args.confirm)
    return 0

def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Лабораторная работа №1, вариант 2")
    parser.add_argument("--login", default=None, help="логин")
    parser.add_argument("--password", default=None, help="пароль")
    parser.add_argument("--confirm", default=None, help="подтверждение пароля")
    parser.add_argument("--demo", action="store_true", help="запустить демонстрацию сценариев")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    setup_logging()
    validator = RegistrationValidator()
    args = parse_args(argv)

    try:
        if args.login is not None and args.password is not None:
            run_single(args, validator)
        else:
            run_demo(validator)
    except KeyboardInterrupt:
        logging.warning("Приложение прервано пользователем")
    except Exception:
        logging.exception("Критическая ошибка приложения")

    logging.info("Приложение завершено")
    return 0


if __name__ == "__main__":
    sys.exit(main())
