"""
Кастомные исключения для API ЛК НПД
"""


class LkNpdNalogApiError(Exception):
    """Базовое исключение для API ЛК НПД"""
    pass


class AuthenticationError(LkNpdNalogApiError):
    """Ошибка аутентификации"""
    pass


class ReceiptError(LkNpdNalogApiError):
    """Ошибка при работе с чеками"""
    pass


class InvalidReasonError(ReceiptError):
    """Неверная причина отмены чека"""
    pass


class HttpError(LkNpdNalogApiError):
    """HTTP ошибка"""
    def __init__(self, message, status_code=None, response=None):
        super().__init__(message)
        self.status_code = status_code
        self.response = response


class ConnectionError(HttpError):
    """Ошибка подключения"""
    pass
