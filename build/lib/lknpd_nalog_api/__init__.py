"""
lknpd_nalog_api - Библиотека для работы с API ЛК НПД (Мой налог)

Позволяет создавать и отменять чеки для самозанятых
"""

from .api import LkNpdNalogApi
from .exceptions import (
    LkNpdNalogApiError,
    AuthenticationError,
    ReceiptError,
    InvalidReasonError,
    HttpError,
    ConnectionError
)

__version__ = '1.0.0'
__author__ = 'Your Name'
__all__ = [
    'LkNpdNalogApi',
    'LkNpdNalogApiError',
    'AuthenticationError',
    'ReceiptError',
    'InvalidReasonError',
    'HttpError',
    'ConnectionError',
]
