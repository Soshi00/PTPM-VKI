"""Конфигурация сквозного логирования: файл + консоль."""

import logging
import os
import sys

LOG_DIR_NAME = "logs"
LOG_FILE_NAME = "file_txt.log"
LOG_FORMAT = "%(asctime)s | [%(levelname)-7s] | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
LOG_LEVEL = logging.DEBUG


def get_log_dir(base_dir: str = None) -> str:
    base_dir = base_dir or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, LOG_DIR_NAME)


class Utf8StreamHandler(logging.StreamHandler):
    """Консольный обработчик, принудительно пишущий в UTF-8.

    Нужен, чтобы кириллица в логах не превращалась в «кракозябры»
    в консоли PyCharm и в cmd по умолчанию с кодировкой cp1251.
    """

    def __init__(self, stream=None) -> None:
        super().__init__(stream or sys.stdout)
        try:
            self.stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def setup_logging(log_dir: str = None, level: int = LOG_LEVEL) -> str:
    """Настраивает логирование в файл и консоль. Возвращает путь к файлу лога."""
    log_dir = log_dir or get_log_dir()
    os.makedirs(log_dir, exist_ok=True)
    log_path = os.path.join(log_dir, LOG_FILE_NAME)

    root_logger = logging.getLogger()
    for handler in list(root_logger.handlers):
        root_logger.removeHandler(handler)

    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    file_handler = logging.FileHandler(log_path, mode="a", encoding="utf-8")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(level)

    console_handler = Utf8StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.setLevel(level)

    root_logger.setLevel(level)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    logging.info("Логгер успешно сконфигурирован")
    logging.info("Логирование ведется в файл: %s", log_path)
    logging.info("Приложение запущено")

    return log_path
