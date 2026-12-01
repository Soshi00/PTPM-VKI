import unittest
import sys
import os

# Добавляем путь к папке src, чтобы тесты видели модули
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.my_project import get_triangle_info


class TestMyProject(unittest.TestCase):

    # --- ТЕСТЫ НА УСПЕШНЫЕ ТРЕУГОЛЬНИКИ ---

    def test_equilateral(self):
        t_type, _ = get_triangle_info("3", "3", "3")
        self.assertEqual(t_type, "равносторонний")

    def test_isosceles(self):
        t_type, _ = get_triangle_info("3", "3", "4")
        self.assertEqual(t_type, "равнобедренный")

    def test_scalene(self):
        t_type, _ = get_triangle_info("3", "4", "5")
        self.assertEqual(t_type, "разносторонний")

    def test_float_sides(self):
        t_type, _ = get_triangle_info("3.5", "4.5", "5.5")
        self.assertEqual(t_type, "разносторонний")

    def test_coordinates_range(self):
        # Проверяем, что координаты влезают в поле 100х100
        _, coords = get_triangle_info("10", "10", "10")
        for (x, y) in coords:
            self.assertTrue(0 <= x <= 100)
            self.assertTrue(0 <= y <= 100)

    def test_coords_are_integers(self):
        _, coords = get_triangle_info("3", "4", "5")
        for (x, y) in coords:
            self.assertIsInstance(x, int)
            self.assertIsInstance(y, int)

    def test_large_sides(self):
        t_type, _ = get_triangle_info("1000", "1000", "1000")
        self.assertEqual(t_type, "равносторонний")

    def test_small_sides(self):
        t_type, _ = get_triangle_info("0.1", "0.1", "0.1")
        self.assertEqual(t_type, "равносторонний")

    def test_symmetric_isosceles(self):
        t_type, _ = get_triangle_info("5", "5", "8")
        self.assertEqual(t_type, "равнобедренный")

    def test_decimal_inputs(self):
        t_type, _ = get_triangle_info("1.1", "2.2", "2.9")
        self.assertEqual(t_type, "разносторонний")

    # --- ТЕСТЫ НА ОШИБКИ (НЕ ТРЕУГОЛЬНИК, КООРДИНАТЫ -1, -1) ---

    def test_not_triangle_inequality(self):
        t_type, coords = get_triangle_info("1", "1", "10")
        self.assertEqual(t_type, "не треугольник")
        self.assertEqual(coords[0], (-1, -1))

    def test_zero_side(self):
        t_type, coords = get_triangle_info("0", "5", "5")
        self.assertEqual(t_type, "не треугольник")
        self.assertEqual(coords[0], (-1, -1))

    def test_negative_side(self):
        t_type, coords = get_triangle_info("-5", "5", "5")
        self.assertEqual(t_type, "не треугольник")
        self.assertEqual(coords[0], (-1, -1))

    def test_all_negative(self):
        t_type, coords = get_triangle_info("-1", "-2", "-3")
        self.assertEqual(t_type, "не треугольник")
        self.assertEqual(coords[0], (-1, -1))

    def test_almost_triangle(self):
        t_type, coords = get_triangle_info("2", "3", "5")
        self.assertEqual(t_type, "не треугольник")
        self.assertEqual(coords[0], (-1, -1))

    # --- ТЕСТЫ НА НЕЧИСЛОВЫЕ ДАННЫЕ (ПУСТАЯ СТРОКА, КООРДИНАТЫ -2, -2) ---

    def test_invalid_string(self):
        t_type, coords = get_triangle_info("abc", "3", "4")
        self.assertEqual(t_type, "")
        self.assertEqual(coords[0], (-2, -2))

    def test_empty_string(self):
        t_type, coords = get_triangle_info("", "3", "4")
        self.assertEqual(t_type, "")
        self.assertEqual(coords[0], (-2, -2))

    def test_special_chars(self):
        t_type, coords = get_triangle_info("@#$", "3", "4")
        self.assertEqual(t_type, "")
        self.assertEqual(coords[0], (-2, -2))

    def test_mixed_invalid(self):
        t_type, coords = get_triangle_info("3", "abc", "5")
        self.assertEqual(t_type, "")
        self.assertEqual(coords[0], (-2, -2))

    def test_spaces_input(self):
        # Пробелы не являются числом для float(), должна сработать ошибка
        t_type, coords = get_triangle_info("   ", "3", "4")
        self.assertEqual(t_type, "")
        self.assertEqual(coords[0], (-2, -2))


if __name__ == '__main__':
    unittest.main()