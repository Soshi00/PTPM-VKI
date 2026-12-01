import unittest
from unittest.mock import MagicMock
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.calculator import TriangleCalculator
from src.database import TriangleDatabase
from src.interfaces import IUserInterface, IExternalService
from src.controller import AppController


class TestLab3(unittest.TestCase):

    def setUp(self):
        # Создаем реальную БД в памяти для тестов
        self.db = TriangleDatabase(":memory:")
        self.calc = TriangleCalculator()

    # --- ЮНИТ ТЕСТЫ (на класс БД) ---

    def test_db_add_and_get(self):
        self.db.add_record(3, 4, 5, "разносторонний", "[(0,0)]", "")
        record = self.db.get_record(3, 4, 5)
        self.assertIsNotNone(record)
        self.assertEqual(record[0], "разносторонний")

    def test_db_delete(self):
        self.db.add_record(3, 4, 5, "разносторонний", "[(0,0)]", "")
        self.db.delete_record(3, 4, 5)
        record = self.db.get_record(3, 4, 5)
        self.assertIsNone(record)

    # --- ИНТЕГРАЦИОННЫЕ ТЕСТЫ (с использованием заглушек Mock) ---

    def test_controller_integration_calculates_and_saves(self):
        # 1. Создаем моки (заглушки)
        mock_ui = MagicMock(spec=IUserInterface)
        mock_ui.get_input.return_value = ("3", "4", "5")  # Имитируем ввод пользователя

        mock_external = MagicMock(spec=IExternalService)  # Заглушка сервера

        # 2. Собираем контроллер
        controller = AppController(self.calc, self.db, mock_ui, mock_external)

        # 3. Вызываем метод
        result = controller.process_request()

        # 4. Проверяем результат
        self.assertIn("Вычислено", result)
        self.assertIn("разносторонний", result)

        # Проверяем, что данные сохранились в БД
        db_record = self.db.get_record(3, 4, 5)
        self.assertIsNotNone(db_record)

        # Проверяем, что сторонний сервис был вызван ровно 1 раз
        mock_external.send_data.assert_called_once()

    def test_controller_integration_gets_from_db(self):
        # 1. Заранее кладем данные в БД
        self.db.add_record(3, 3, 3, "равносторонний", "[(10, 90)]", "")

        # 2. Настраиваем моки
        mock_ui = MagicMock(spec=IUserInterface)
        mock_ui.get_input.return_value = ("3", "3", "3")
        mock_external = MagicMock(spec=IExternalService)

        controller = AppController(self.calc, self.db, mock_ui, mock_external)

        # 3. Вызываем метод
        result = controller.process_request()

        # 4. Проверяем, что данные взяты из БД (там слово "Из БД")
        self.assertIn("Из БД", result)
        self.assertIn("равносторонний", result)
        mock_external.send_data.assert_called_once_with(result)

    def test_controller_handles_invalid_input(self):
        mock_ui = MagicMock(spec=IUserInterface)
        mock_ui.get_input.return_value = ("abc", "4", "5")  # Невалидный ввод
        mock_external = MagicMock(spec=IExternalService)

        controller = AppController(self.calc, self.db, mock_ui, mock_external)
        result = controller.process_request()

        # Проверяем, что ошибка обработана корректно
        self.assertIn("Ошибка", result)

        # Проверяем, что запись с ошибкой сохранилась
        db_record = self.db.get_record("abc", 4, 5)
        self.assertIsNotNone(db_record)
        self.assertEqual(db_record[0], "")


if __name__ == '__main__':
    unittest.main()