# src/crm_client.py – Модуль интеграции с CRM 
import json
import logging
import os
import requests

# Настройка логирования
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


def load_orders_from_json(path: str) -> list[dict]:
    """Читает данные заказов (матриц) из JSON-файла ЛР №5."""
    if not os.path.exists(path):
        logging.error(f'Файл данных не найден: {path}')
        return []
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    # Ожидаем список словарей или словарь с ключом 'orders'
    if isinstance(data, dict) and 'orders' in data:
        return data['orders']
    return data if isinstance(data, list) else []


def call_crm_method(webhook_url: str, method: str, payload: dict, timeout: int = 10) -> dict | None:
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


def find_or_create_contact(webhook_url: str, client: dict, timeout: int) -> int | None:
    """Ищет контакт по телефону. Если не найден — создаёт новый."""
    # 1. Поиск по телефону (защита от дубликатов)
    search_payload = {"fields": {"PHONE": client["phone"]}}
    search_res = call_crm_method(webhook_url, "crm.contact.list", search_payload, timeout)
    if search_res and search_res.get("result"):
        existing_id = search_res["result"][0]["ID"]
        logging.info(f"Контакт с телефоном {client['phone']} уже существует (ID={existing_id})")
        print(f"Найден существующий контакт ID={existing_id} (дубликат не создаётся)")
        return existing_id

    # 2. Создание нового контакта
    contact_data = {
        "fields": {
            "NAME": client["name"],
            "LAST_NAME": client["last_name"],
            "PHONE": [{"VALUE": client["phone"], "VALUE_TYPE": "WORK"}]
        }
    }
    contact_res = call_crm_method(webhook_url, "crm.contact.add", contact_data, timeout)
    if not contact_res:
        return None
    contact_id = contact_res.get("result")
    print(f"Контакт создан в CRM. ID контакта: {contact_id}")
    return contact_id


def create_deal(webhook_url: str, contact_id: int, order: dict, timeout: int):
    """Создаёт сделку с параметрами матрицы и привязкой к контакту."""
    deal_title = f"Заказ №{order.get('id', '?')}: матрица {order.get('rows', '?')}x{order.get('cols', '?')}"
    deal_data = {
        "fields": {
            "TITLE": deal_title,
            "OPPORTUNITY": order.get('amount', 0),
            "CURRENCY_ID": "RUB",
            "CONTACT_ID": contact_id,
            "COMMENTS": (
                f"Тип элементов: {order.get('element_type', 'float')}; "
                f"плотность: {order.get('density', 1.0)}; "
                f"цель: {order.get('purpose', 'analyze')}; "
                f"метод: {order.get('method', 'не определён')}"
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

    data_path = os.path.join(os.path.dirname(__file__), 'matrix_data.json')
    orders = load_orders_from_json(data_path)

    if not orders:
        # fallback, если JSON пустой
        orders = [{
            'id': 105, 'rows': 5, 'cols': 5,
            'element_type': 'float', 'density': 0.9,
            'purpose': 'solve', 'method': 'Метод Гаусса / LU-разложение',
            'amount': 55000,
            'client': {'name': 'Иван', 'last_name': 'Петров', 'phone': '+79001234567'}
        }]

    print(f'Загружено заказов из matrix_data.json: {len(orders)}')
    for order in orders:
        client = order.get('client', {
            'name': 'Иван', 'last_name': 'Петров', 'phone': '+79001234567'
        })
        contact_id = find_or_create_contact(CRM_URL, client, TIMEOUT)
        if contact_id:
            create_deal(CRM_URL, contact_id, order, TIMEOUT)