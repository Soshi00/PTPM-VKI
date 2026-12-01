import math


def get_triangle_info(a_str, b_str, c_str):
    # 1. Проверка на нечисловые данные
    try:
        a = float(a_str)
        b = float(b_str)
        c = float(c_str)
    except ValueError:
        # Невалидные (нечисловые) данные
        return "", [(-2, -2), (-2, -2), (-2, -2)]

    # 2. Проверка на положительные числа
    if a <= 0 or b <= 0 or c <= 0:
        # Ошибочные числовые данные (отрицательные или нули)
        return "не треугольник", [(-1, -1), (-1, -1), (-1, -1)]

    # 3. Проверка неравенства треугольника
    if a + b <= c or a + c <= b or b + c <= a:
        return "не треугольник", [(-1, -1), (-1, -1), (-1, -1)]

    # 4. Определение типа
    if a == b == c:
        t_type = "равносторонний"
    elif a == b or a == c or b == c:
        t_type = "равнобедренный"
    else:
        t_type = "разносторонний"

    # 5. Расчет координат в поле 100x100
    max_side = max(a, b, c)
    scale = 80.0 / max_side
    sa, sb, sc = a * scale, b * scale, c * scale

    x1, y1 = 10, 90
    x2, y2 = 10 + int(sc), 90

    if x2 == x1:
        x3 = x1
    else:
        x3 = int((sa ** 2 - sb ** 2 + x2 ** 2 - x1 ** 2) / (2.0 * (x2 - x1)))

    y3_sq = sa ** 2 - (x3 - x1) ** 2
    y3 = 90 - int(math.sqrt(max(0, y3_sq)))

    x3 = max(0, min(100, x3))
    y3 = max(0, min(100, y3))

    return t_type, [(x1, y1), (x2, y2), (x3, y3)]