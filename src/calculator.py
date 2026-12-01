import math

class TriangleCalculator:
    def get_triangle_info(self, a_str, b_str, c_str):
        try:
            a = float(a_str)
            b = float(b_str)
            c = float(c_str)
        except ValueError:
            return "", [(-2, -2), (-2, -2), (-2, -2)]

        if a <= 0 or b <= 0 or c <= 0 or a + b <= c or a + c <= b or b + c <= a:
            return "не треугольник", [(-1, -1), (-1, -1), (-1, -1)]

        if a == b == c:
            t_type = "равносторонний"
        elif a == b or a == c or b == c:
            t_type = "равнобедренный"
        else:
            t_type = "разносторонний"

        # Упрощенный расчет координат для лабы 3
        return t_type, [(10, 90), (90, 90), (50, 10)]