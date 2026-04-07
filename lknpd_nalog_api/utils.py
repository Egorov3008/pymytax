"""
Вспомогательные функции для API ЛК НПД
"""

import secrets
import string
from datetime import datetime, timezone
from typing import Optional

import pytz


def generate_device_id(length: int = 20) -> str:
    """
    Генерация случайного идентификатора устройства
    
    Args:
        length: Длина строки (по умолчанию 20)
    
    Returns:
        Случайная строка из букв и цифр
    """
    characters = string.ascii_letters + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))


def get_utc_time(timezone_str: str = 'Europe/Moscow') -> str:
    """
    Получение текущего времени в ISO 8601 формате для указанного часового пояса
    
    Args:
        timezone_str: Строка часового пояса (по умолчанию Europe/Moscow)
    
    Returns:
        Время в ISO 8601 формате
    """
    tz = pytz.timezone(timezone_str)
    now = datetime.now(tz)
    return now.isoformat()


def validate_receipt_reason(reason: str) -> bool:
    """
    Проверка валидности причины отмены чека
    
    Args:
        reason: Причина отмены (CANCEL или REFUND)
    
    Returns:
        True если причина валидна
    """
    return reason in ['CANCEL', 'REFUND']


def get_reason_comment(reason: str) -> Optional[str]:
    """
    Получение комментария для причины отмены чека
    
    Args:
        reason: Причина отмены (CANCEL или REFUND)
    
    Returns:
        Комментарий на русском языке
    """
    reason_comments = {
        'CANCEL': 'Чек сформирован ошибочно',
        'REFUND': 'Возврат средств'
    }
    return reason_comments.get(reason)
