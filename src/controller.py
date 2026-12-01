class AppController:
    def __init__(self, calculator, db, ui, external_service):
        self.calculator = calculator
        self.db = db
        self.ui = ui
        self.external_service = external_service

    def process_request(self):
        # 1. Получаем данные от пользователя
        a, b, c = self.ui.get_input()

        # 2. Проверяем БД
        record = self.db.get_record(a, b, c)

        if record:
            # Если есть в БД, берем оттуда
            t_type, coords_str, err_msg = record
            result_msg = f"Из БД: Тип={t_type}, Координаты={coords_str}"
        else:
            # Если нет, вычисляем и сохраняем
            t_type, coords = self.calculator.get_triangle_info(a, b, c)
            err_msg = "" if t_type else "Ошибка ввода или невалидные данные"
            self.db.add_record(a, b, c, t_type, coords, err_msg)
            result_msg = f"Вычислено: Тип={t_type}, Координаты={coords}"

        # 3. Отправляем результат стороннему сервису
        self.external_service.send_data(result_msg)

        return result_msg