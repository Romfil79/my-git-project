# crm_client.py – Модуль интеграции с CRM (Вариант 1: Обработка матриц, Битрикс24, REST API)
import json
import logging
import requests

# Настройка логирования (пригодится и для Уровня 2)
logging.basicConfig(
    filename='crm_sync.log',
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    encoding='utf-8'
)


def load_config(path: str = 'config.json') -> dict:
    """Загружает конфигурацию CRM из файла."""
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def call_crm_method(webhook_url: str, method: str, payload: dict,
                    timeout: int = 10) -> dict | None:
    """Отправляет POST-запрос к методу REST API CRM с обработкой ошибок."""
    url = f"{webhook_url.rstrip('/')}/{method}.json"
    try:
        response = requests.post(url, json=payload, timeout=timeout)
        response.raise_for_status()
        result = response.json()
        logging.info(f"Успешный вызов {method}: результат={result}")
        return result
    except requests.exceptions.RequestException as err:
        logging.error(f"Ошибка при обращении к CRM ({method}): {err}")
        print(f"Ошибка соединения с CRM: {err}")
        return None


def create_contact_and_deal(webhook_url: str, client: dict, order: dict,
                            timeout: int = 10):
    """Операция 1: создание контакта. Операция 2: создание сделки с параметрами матрицы."""
    # 1. Контакт
    contact_data = {
        "fields": {
            "NAME": client["name"],
            "LAST_NAME": client["last_name"],
            "PHONE": [{"VALUE": client["phone"], "VALUE_TYPE": "WORK"}]
        }
    }
    contact_res = call_crm_method(webhook_url, "crm.contact.add", contact_data, timeout)
    if not contact_res:
        return
    contact_id = contact_res.get("result")
    print(f"Контакт создан в CRM. ID контакта: {contact_id}")

    # 2. Сделка — в заголовке и полях передаём расчётные параметры матрицы
    deal_title = (
        f"Заказ №{order['id']}: матрица {order['rows']}x{order['cols']}, "
        f"метод: {order['method']}"
    )
    deal_data = {
        "fields": {
            "TITLE": deal_title,
            "OPPORTUNITY": order["amount"],
            "CURRENCY_ID": "RUB",
            "CONTACT_ID": contact_id,
            "COMMENTS": (
                f"Тип элементов: {order['element_type']}; "
                f"плотность: {order['density']}; "
                f"цель: {order['purpose']}; "
                f"рекомендация ЭС: {order['method']}"
            )
        }
    }
    deal_res = call_crm_method(webhook_url, "crm.deal.add", deal_data, timeout)
    if deal_res:
        print(f"Сделка успешно создана! ID сделки: {deal_res.get('result')}")


if __name__ == '__main__':
    cfg = load_config()
    CRM_URL = cfg['crm_webhook_url']
    TIMEOUT = cfg.get('timeout_seconds', 10)

    # Пример данных клиента и заказа (параметры матрицы — из предметной области Варианта 1)
    sample_client = {'name': 'Иван', 'last_name': 'Петров', 'phone': '+79001234567'}
    sample_order = {
        'id': 105,
        'rows': 5, 'cols': 5,
        'element_type': 'float',
        'density': 0.9,
        'purpose': 'solve',
        'method': 'Метод Гаусса / LU-разложение',
        'amount': 55000
    }

    create_contact_and_deal(CRM_URL, sample_client, sample_order, TIMEOUT)
