import unittest
import sys
import os
import datetime

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.delivery_service import calculate_delivery_cost


class TestDeliveryService(unittest.TestCase):

    def test_basic_calculation(self):
        # Обычная посылка, 2 кг, 100 км. (200 + 100*5) = 700
        cost, date = calculate_delivery_cost(2.0, 100, "обычный")
        self.assertEqual(cost, 700)

    def test_invalid_weight_too_low(self):
        cost, date = calculate_delivery_cost(0.05, 100, "обычный")
        self.assertEqual(cost, -1)
        self.assertEqual(date, "0000-00-00")

    def test_invalid_weight_too_high(self):
        cost, date = calculate_delivery_cost(55.0, 100, "обычный")
        self.assertEqual(cost, -1)

    def test_invalid_distance_too_low(self):
        cost, date = calculate_delivery_cost(2.0, 0, "обычный")
        self.assertEqual(cost, -1)

    def test_invalid_distance_too_high(self):
        cost, date = calculate_delivery_cost(2.0, 6000, "обычный")
        self.assertEqual(cost, -1)

    def test_invalid_package_type(self):
        cost, date = calculate_delivery_cost(2.0, 100, "стекло")
        self.assertEqual(cost, -1)

    def test_fragile_package_cost(self):
        # 700 + 300 = 1000
        cost, date = calculate_delivery_cost(2.0, 100, "хрупкий")
        self.assertEqual(cost, 1000)

    def test_dangerous_package_cost(self):
        # 700 + 1000 = 1700
        cost, date = calculate_delivery_cost(2.0, 100, "опасный")
        self.assertEqual(cost, 1700)

    def test_heavy_package_cost(self):
        # Вес 25 кг -> коэф 1.5. (200 + 500) * 1.5 = 1050
        cost, date = calculate_delivery_cost(25.0, 100, "обычный")
        self.assertEqual(cost, 1050)

    def test_medium_package_cost(self):
        # Вес 10 кг -> коэф 1.2. (200 + 500) * 1.2 = 840
        cost, date = calculate_delivery_cost(10.0, 100, "обычный")
        self.assertEqual(cost, 840)

    # --- ТЕСТЫ НА ПОИСК БАГОВ (БУДУТ ПАДАТЬ) ---

    def test_boundary_weight_5_should_multiply(self):
        # БАГ 1: Вес ровно 5.0 должен иметь коэффициент 1.2, но в коде стоит `> 5.0`
        # Ожидаем: (200 + 500) * 1.2 = 840
        cost, date = calculate_delivery_cost(5.0, 100, "обычный")
        self.assertEqual(cost, 840)  # Этот тест упадет!

    def test_express_cost_must_be_higher(self):
        # БАГ 2: Экспресс-доставка должна быть дороже, а в коде `total_cost *= 0.5`
        # Ожидаем, что экспресс будет стоить хотя бы больше обычной (700)
        normal_cost, _ = calculate_delivery_cost(2.0, 100, "обычный")
        express_cost, _ = calculate_delivery_cost(2.0, 100, "обычный", is_express=True)
        self.assertGreater(express_cost, normal_cost)  # Этот тест упадет!

    def test_express_time_min_one_day(self):
        # БАГ 3: Экспресс-доставка на 500 км. Обычно 1 день. Экспресс 1 // 2 = 0 дней.
        # Дата не должна быть равна дате отправки (2026-09-03).
        _, date = calculate_delivery_cost(2.0, 500, "обычный", is_express=True)
        self.assertNotEqual(date, "2026-09-03")  # Этот тест упадет!

    # --- ОБЫЧНЫЕ ТЕСТЫ ВРЕМЕНИ ---

    def test_normal_delivery_time(self):
        # 1000 км -> 1000 // 500 = 2 дня. Отправка 2026-09-03 -> 2026-09-05
        _, date = calculate_delivery_cost(2.0, 1000, "обычный")
        self.assertEqual(date, "2026-09-05")

    def test_express_delivery_time(self):
        # 1000 км -> 2 дня -> экспресс 2 // 2 = 1 день. Отправка 2026-09-03 -> 2026-09-04
        _, date = calculate_delivery_cost(2.0, 1000, "обычный", is_express=True)
        self.assertEqual(date, "2026-09-04")

    def test_min_distance_time(self):
        # Дистанция 1 км. max(1, 0) = 1 день.
        _, date = calculate_delivery_cost(2.0, 1, "обычный")
        self.assertEqual(date, "2026-09-04")

    def test_boundary_weight_20(self):
        # Вес 20.0 -> должен сработать elif weight >= 20.0 (коэф 1.5)
        cost, _ = calculate_delivery_cost(20.0, 100, "обычный")
        self.assertEqual(cost, 1050)

    def test_boundary_weight_0_1(self):
        # Минимальный допустимый вес
        cost, _ = calculate_delivery_cost(0.1, 100, "обычный")
        self.assertEqual(cost, 700)

    def test_boundary_weight_50(self):
        # Максимальный допустимый вес
        cost, _ = calculate_delivery_cost(50.0, 100, "обычный")
        self.assertEqual(cost, 1050)

    def test_fragile_and_express(self):
        # 700 + 300 = 1000. Если экспресс * 0.5, то 500.
        cost, _ = calculate_delivery_cost(2.0, 100, "хрупкий", is_express=True)
        self.assertEqual(cost, 500)  # Намеренно проверяем текущую (багованную) логику


if __name__ == '__main__':
    unittest.main()