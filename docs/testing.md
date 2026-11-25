# Отчет о тестировании

## Методы
- **Черный ящик:** Эквивалентное разбиение, граничные значения.
- **Белый ящик:** Покрытие решений (isinstance float/int в print_matrix), покрытие условий.
- **Интеграция:** Проверка связки process_module -> output_module.

## Метрики покрытия
- input_module.py: 82%
- process_module.py: 100%
- output_module.py: 100%
- **Общее покрытие: 94%**

## Баг-репорты
**BUG-001:** Отсутствие FileNotFoundError в load_matrix_from_json.
- **Статус:** Исправлено, покрыто тестом.