"""
Пример использования API ЛК НПД (Мой налог)
"""

from lknpd_nalog_api import LkNpdNalogApi


def main():
    # Инициализация API
    api = LkNpdNalogApi(
        username='Логин для ЛК ФНС (обязательно)',
        password='Пароль для ЛК ФНС (обязательно)',
        timezone='Asia/Yekaterinburg'  # Необязательно, по умолчанию Europe/Moscow
    )
    
    # Создание нового чека
    print('=' * 50)
    print('Создание нового чека')
    print('=' * 50)
    
    success = api.create_receipt(
        name='Название товара',
        amount=149,
        client_contact_phone=None,
        client_display_name=None
    )
    
    if not api.error:
        print(f"receiptUuid: {api.receipt_uuid}")
        print(f"receiptUrlPrint: {api.receipt_url_print}")
        print(f"receiptUrlJson: {api.receipt_url_json}")
    else:
        print(f"errorMessage: {api.error_message}")
        print(f"errorExceptionMessage: {api.error_exception_message}")
    
    # Отмена ранее выданного чека
    print('\n' + '=' * 50)
    print('Отмена ранее выданного чека')
    print('=' * 50)
    
    if api.receipt_uuid:
        success = api.cancel_receipt(
            reason='CANCEL',  # или 'REFUND'
            receipt_uuid=api.receipt_uuid
        )
        
        if not api.error:
            print(f"receiptUuid: {api.receipt_uuid}")
        else:
            print(f"errorMessage: {api.error_message}")
            print(f"errorExceptionMessage: {api.error_exception_message}")
    else:
        print("Невозможно отменить чек - нет receipt_uuid")
    
    # Вывод полного ответа
    print('\n' + '=' * 50)
    print('Response')
    print('=' * 50)
    print(api.response)


if __name__ == '__main__':
    main()
