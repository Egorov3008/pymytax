"""
Основной класс API для работы с ЛК НПД (самозанятые)
"""

import logging
from typing import Optional, Dict, Any

import requests

from .exceptions import (
    AuthenticationError,
    ReceiptError,
    InvalidReasonError,
    ConnectionError,
    LkNpdNalogApiError
)
from .utils import (
    generate_device_id,
    get_utc_time,
    validate_receipt_reason,
    get_reason_comment
)

logger = logging.getLogger(__name__)


class LkNpdNalogApi:
    """
    Клиент для API ЛК НПД (Мой налог)
    
    Позволяет создавать и отменять чеки для самозанятых
    """
    
    def __init__(self, username: str, password: str, timezone: str = 'Europe/Moscow'):
        """
        Инициализация API
        
        Args:
            username: Логин для ЛК ФНС
            password: Пароль для ЛК ФНС
            timezone: Часовой пояс (по умолчанию Europe/Moscow)
        """
        self.api_url = 'https://lknpd.nalog.ru/api/v1'
        self.username = username
        self.password = password
        self.timezone = timezone
        
        # Внутренние переменные
        self._source_device_id = generate_device_id()
        self._token: Optional[str] = None
        self._inn: Optional[str] = None
        self._receipt_uuid: Optional[str] = None
        self._receipt_url_print: Optional[str] = None
        self._receipt_url_json: Optional[str] = None
        self._response: Optional[Dict[str, Any]] = None
        self._error: bool = False
        self._error_message: Optional[str] = None
        self._error_exception_message: Optional[str] = None
        
        # HTTP сессия для сохранения cookies
        self._session = requests.Session()
        self._session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
            'Cache-Control': 'no-cache',
            'Pragma': 'no-cache'
        })
    
    # Properties для доступа к данным
    @property
    def error(self) -> bool:
        """Наличие ошибок"""
        return self._error
    
    @property
    def error_message(self) -> Optional[str]:
        """Сообщение об ошибке"""
        return self._error_message
    
    @property
    def error_exception_message(self) -> Optional[str]:
        """Сообщение об исключении"""
        return self._error_exception_message
    
    @property
    def receipt_uuid(self) -> Optional[str]:
        """Идентификатор чека"""
        return self._receipt_uuid
    
    @property
    def receipt_url_print(self) -> Optional[str]:
        """Ссылка на печатную форму чека"""
        return self._receipt_url_print
    
    @property
    def receipt_url_json(self) -> Optional[str]:
        """Ссылка на данные чека в JSON"""
        return self._receipt_url_json
    
    @property
    def response(self) -> Optional[Dict[str, Any]]:
        """Последний ответ от сервера"""
        return self._response
    
    @property
    def inn(self) -> Optional[str]:
        """ИНН пользователя"""
        return self._inn
    
    def _set_error(self, message: str, exception_message: Optional[str] = None):
        """
        Установка состояния ошибки
        
        Args:
            message: Сообщение об ошибке
            exception_message: Сообщение об исключении
        """
        self._error = True
        self._error_message = message
        self._error_exception_message = exception_message
        logger.error(f"Error: {message} | Exception: {exception_message}")
    
    def _clear_error(self):
        """Очистка состояния ошибки"""
        self._error = False
        self._error_message = None
        self._error_exception_message = None
    
    def create_receipt(self, name: str, amount: float, 
                      client_contact_phone: Optional[str] = None,
                      client_display_name: Optional[str] = None) -> bool:
        """
        Создание нового чека
        
        Args:
            name: Название товара/услуги
            amount: Сумма в рублях
            client_contact_phone: Телефон клиента (необязательно)
            client_display_name: Имя клиента (необязательно)
        
        Returns:
            True если чек успешно создан
        """
        try:
            self._authenticate()
            
            if self._error:
                return False
            
            payload = {
                'operationTime': get_utc_time(self.timezone),
                'requestTime': get_utc_time(self.timezone),
                'services': [
                    {
                        'name': name,
                        'amount': amount,
                        'quantity': 1,
                    }
                ],
                'totalAmount': amount,
                'client': {
                    'contactPhone': client_contact_phone,
                    'displayName': client_display_name,
                    'inn': None,
                    'incomeType': 'FROM_INDIVIDUAL'
                },
                'paymentType': 'CASH',
                'ignoreMaxTotalIncomeRestriction': False,
            }
            
            return self._make_request('createReceipt', payload)
            
        except Exception as e:
            self._set_error(f"Ошибка при создании чека: {str(e)}", str(e))
            return False
    
    def cancel_receipt(self, reason: str, receipt_uuid: str) -> bool:
        """
        Отмена ранее выданного чека
        
        Args:
            reason: Причина отмены (CANCEL или REFUND)
            receipt_uuid: ID чека
        
        Returns:
            True если чек успешно отменен
        """
        try:
            self._authenticate()
            
            if self._error:
                return False
            
            if not validate_receipt_reason(reason):
                self._set_error(
                    'Неверно выбрана причина возврата (CANCEL, REFUND)',
                    'cancel.invalid_reason'
                )
                return False
            
            payload = {
                'operationTime': get_utc_time(self.timezone),
                'requestTime': get_utc_time(self.timezone),
                'comment': get_reason_comment(reason),
                'receiptUuid': receipt_uuid
            }
            
            return self._make_request('cancelReceipt', payload)
            
        except Exception as e:
            self._set_error(f"Ошибка при отмене чека: {str(e)}", str(e))
            return False
    
    def _authenticate(self) -> bool:
        """
        Аутентификация в системе
        
        Returns:
            True если аутентификация успешна
        """
        # Если токен уже есть, не нужно заново-authenticated
        if self._token:
            return True
        
        payload = {
            'username': self.username,
            'password': self.password,
            'deviceInfo': {
                'sourceDeviceId': self._source_device_id,
                'sourceType': 'WEB',
                'appVersion': '1.0.0',
                'metaDetails': {
                    'userAgent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
                                'AppleWebKit/537.36 (KHTML, like Gecko) '
                                'Chrome/88.0.4324.150 Safari/537.36'
                }
            }
        }
        
        return self._make_request('authLkfl', payload)
    
    def _make_request(self, method: str, payload: Dict[str, Any]) -> bool:
        """
        Выполнение HTTP запроса к API
        
        Args:
            method: Название метода (authLkfl, createReceipt, cancelReceipt)
            payload: Данные для отправки
        
        Returns:
            True если запрос успешен
        """
        methods = {
            'authLkfl': {
                'endpoint': '/auth/lkfl',
                'required_token': False
            },
            'createReceipt': {
                'endpoint': '/income',
                'required_token': True
            },
            'cancelReceipt': {
                'endpoint': '/cancel',
                'required_token': True
            },
        }
        
        if method not in methods:
            self._set_error(f"Неизвестный метод: {method}")
            return False
        
        method_config = methods[method]
        url = f"{self.api_url}{method_config['endpoint']}"
        
        # Добавляем токен авторизации если требуется
        headers = {}
        if method_config['required_token']:
            if not self._token:
                self._set_error("Отсутствует токен авторизации")
                return False
            headers['Authorization'] = f'Bearer {self._token}'
        
        try:
            response = self._session.post(url, json=payload, headers=headers)
            response.raise_for_status()
            
            json_data = response.json()
            self._response = json_data
            
            # Проверяем на наличие ошибок в ответе
            if json_data.get('exceptionMessage') or json_data.get('code'):
                self._set_error(
                    json_data.get('message'),
                    json_data.get('code') or json_data.get('exceptionMessage')
                )
                return False
            
            # Обрабатываем успешный ответ
            if not method_config['required_token']:
                # Ответ от аутентификации
                self._token = json_data.get('token')
                profile = json_data.get('profile', {})
                self._inn = profile.get('inn')
            else:
                # Ответ от работы с чеками
                approved_uuid = json_data.get('approvedReceiptUuid')
                income_info = json_data.get('incomeInfo', {})
                receipt_uuid = approved_uuid or income_info.get('approvedReceiptUuid')
                
                self._receipt_uuid = receipt_uuid
                if receipt_uuid and self._inn:
                    self._receipt_url_print = (
                        f"{self.api_url}/receipt/{self._inn}/{receipt_uuid}/print"
                    )
                    self._receipt_url_json = (
                        f"{self.api_url}/receipt/{self._inn}/{receipt_uuid}/json"
                    )
            
            self._clear_error()
            return True
            
        except requests.exceptions.ConnectionError as e:
            self._set_error(f"Ошибка подключения к {url}", str(e))
            raise ConnectionError(f"Не удалось подключиться к {url}", response=str(e))
            
        except requests.exceptions.HTTPError as e:
            self._set_error(f"HTTP ошибка: {str(e)}", str(e))
            raise LkNpdNalogApiError(f"HTTP ошибка: {str(e)}")
            
        except requests.exceptions.RequestException as e:
            self._set_error(f"Ошибка запроса: {str(e)}", str(e))
            raise LkNpdNalogApiError(f"Ошибка запроса: {str(e)}")
            
        except ValueError as e:
            self._set_error(f"Ошибка парсинга JSON ответа: {str(e)}", str(e))
            raise LkNpdNalogApiError(f"Ошибка парсинга JSON: {str(e)}")
