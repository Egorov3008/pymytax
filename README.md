# lknpd-nalog-api

Библиотека для формирования и отмены чеков для самозанятых (пользователей "Мой налог")

## Установка

```bash
pip install lknpd-nalog-api
```

Или установите из исходников:

```bash
pip install .
```

## Методы

### Подключение библиотеки

```python
from lknpd_nalog_api import LkNpdNalogApi

api = LkNpdNalogApi(
    'Логин для ЛК ФНС (обязательно)',
    'Пароль для ЛК ФНС (обязательно)',
    'Asia/Yekaterinburg'  # Часовой пояс (необязательно, нужен для верного отображения времени в чеке). По умолчанию - Europe/Moscow
)
```

### Создание нового чека

```python
success = api.create_receipt(
    name='Название товара',
    amount=149,
    client_contact_phone=None,
    client_display_name=None
)
```

### Отмена ранее выданного чека

```python
success = api.cancel_receipt(
    reason='CANCEL',
    # CANCEL - Чек сформирован ошибочно
    # REFUND - Возврат средств
    receipt_uuid='20aabbccdd'  # ID чека
)
```

### Методы данных

```python
# Наличие ошибок
print(api.error)

# Сообщения об ошибке
print(api.error_message)
print(api.error_exception_message)

# Идентификатор чека (созданного или отмененного)
print(api.receipt_uuid)

# Ссылка на печатную форму чека
print(api.receipt_url_print)

# Ссылка на данные чека в JSON
print(api.receipt_url_json)

# Ответ на запрос
print(api.response)

# ИНН пользователя
print(api.inn)
```

### Валидация

```python
if not api.error:
    # Все в порядке
    print(f"receiptUuid: {api.receipt_uuid}")
else:
    # Ошибка
    print(f"errorMessage: {api.error_message}")
    print(f"errorExceptionMessage: {api.error_exception_message}")
```

### Обработка исключений

```python
from lknpd_nalog_api import (
    LkNpdNalogApi, 
    AuthenticationError, 
    ReceiptError,
    ConnectionError
)

try:
    success = api.create_receipt(
        name='Товар',
        amount=100
    )
except ConnectionError as e:
    print(f"Ошибка подключения: {e}")
except AuthenticationError as e:
    print(f"Ошибка аутентификации: {e}")
except ReceiptError as e:
    print(f"Ошибка при работе с чеком: {e}")
```

### Пример использования

Примеры использования приведены в `example.py`

```bash
python example.py
```
