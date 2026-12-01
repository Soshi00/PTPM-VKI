from abc import ABC, abstractmethod

class IUserInterface(ABC):
    @abstractmethod
    def get_input(self):
        pass

class IExternalService(ABC):
    @abstractmethod
    def send_data(self, data: str):
        pass


# --- Реализации ---

class ConsoleUserInterface(IUserInterface):
    def get_input(self):
        a = input("Введите сторону A: ")
        b = input("Введите сторону B: ")
        c = input("Введите сторону C: ")
        return a, b, c

class EmailService(IExternalService):
    def send_data(self, data: str):
        print(f"[Сторонний сервер] Данные отправлены: {data}")