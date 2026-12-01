import logging
import sys
import os
from src.triangle_logic import get_triangle_info

# Создаем папку Logs, если её нет
if not os.path.exists("logs"):
    os.makedirs("logs")

# Настройка логгера строго по заданию
log_format = "%(asctime)s | [%(levelname)-7s] | %(message)s"
date_format = "%Y-%m-%d %H:%M:%S"

logging.basicConfig(
    level=logging.DEBUG,
    format=log_format,
    datefmt=date_format,
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("logs/file_txt.log", encoding="utf-8")
    ]
)

def main():
    logging.info("Логгер успешно сконфигурирован")
    logging.info("Приложение запущено")

    print("Введите длину стороны A:")
    a = input()
    print("Введите длину стороны B:")
    b = input()
    print("Введите длину стороны C:")
    c = input()

    # Логируем параметры запроса
    logging.info(f"Параметры запроса: A={a}, B={b}, C={c}")

    # Вызываем логику
    t_type, coords = get_triangle_info(a, b, c)

    # Логируем результат или ошибку
    if coords[0] == (-2, -2):
        logging.error(f"Ошибка валидации: введены нечисловые данные. A={a}, B={b}, C={c}")
    elif t_type == "не треугольник":
        logging.warning(f"Ошибочные данные: треугольник невозможен. A={a}, B={b}, C={c}")
    else:
        logging.info(f"Результат вычислений: Тип={t_type}, Координаты={coords}")

    # Вывод в консоль
    print("\n--- Результат ---")
    print(f"Тип треугольника: {t_type}")
    print(f"Координаты: {coords}")

if __name__ == "__main__":
    main()