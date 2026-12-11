# src/expert_system.py
# ЭС: Выбор метода обработки матрицы (Вариант 1, Уровень 2)
import json
import os


def classify_size(rows: int, cols: int) -> str:
    n = max(rows, cols)
    if n <= 10:
        return 'small'
    elif n <= 100:
        return 'medium'
    else:
        return 'large'


def run_expert_system(facts: dict) -> tuple[list[str], list[str]]:
    """
    Механизм прямого вывода с расширенным объяснением.
    """
    recommendations = []
    applied_rules = []

    rows = facts.get('rows', 0)
    cols = facts.get('cols', 0)
    element_type = facts.get('element_type', 'float')
    purpose = facts.get('purpose', 'analyze')
    density = facts.get('density', 1.0)

    is_square = (rows == cols)
    is_sparse = density < 0.5
    size_class = classify_size(rows, cols)

    # Формируем базовое объяснение
    applied_rules.append(
        f"Анализ фактов: размер {rows}x{cols} (класс: {size_class}), "
        f"тип: {element_type}, плотность: {density}"
    )

    # Правило 1
    if rows < 1 or cols < 1:
        recommendations.append('ОШИБКА: некорректный размер матрицы')
        applied_rules.append(
            'Правило 1: rows < 1 или cols < 1 -> ошибка ввода'
        )
        return recommendations, applied_rules

    # Правило 2
    if element_type == 'complex':
        recommendations.append(
            'Использовать numpy.linalg / sympy (комплексные числа)'
        )
        applied_rules.append(
            'Правило 2: element_type == complex -> библиотечные методы'
        )

    # Правило 3
    if is_sparse and size_class == 'large':
        recommendations.append(
            'Использовать разреженные структуры scipy.sparse'
        )
        applied_rules.append(
            'Правило 3: разреженная (density < 0.5) И большая (n > 100) '
            '-> scipy.sparse'
        )

    # Правила 4-6
    if purpose == 'solve':
        if is_square and size_class == 'small':
            recommendations.append(
                'Метод Гаусса (прямой метод) или LU-разложение'
            )
            applied_rules.append(
                'Правило 4: цель solve, квадратная (rows==cols), '
                'small (n<=10) -> Гаусс/LU'
            )
        elif is_square and size_class == 'medium':
            recommendations.append(
                'LU-разложение или итерационный метод'
            )
            applied_rules.append(
                'Правило 5: цель solve, квадратная, medium (10<n<=100) '
                '-> LU/итерации'
            )
        elif not is_square:
            recommendations.append(
                'Метод наименьших квадратов (numpy.linalg.lstsq)'
            )
            applied_rules.append(
                'Правило 6: цель solve, неквадратная (rows != cols) -> lstsq'
            )

    # Правила 7-8
    if purpose == 'eigen':
        if is_square and facts.get('is_symmetric', False):
            recommendations.append(
                'Использовать numpy.linalg.eigh (симметричная матрица)'
            )
            applied_rules.append(
                'Правило 7: цель eigen, симметричная -> eigh'
            )
        else:
            recommendations.append(
                'Использовать numpy.linalg.eig (общий случай)'
            )
            applied_rules.append(
                'Правило 8: цель eigen, несимметричная/неквадратная -> eig'
            )

    # Правила 9-10
    if purpose == 'multiply':
        if size_class == 'large':
            recommendations.append(
                'Алгоритм Штрассена или numpy.dot (большая матрица)'
            )
            applied_rules.append(
                'Правило 9: цель multiply, large -> Штрассен/numpy.dot'
            )
        else:
            recommendations.append(
                'Стандартное матричное умножение (numpy.dot)'
            )
            applied_rules.append(
                'Правило 10: цель multiply, small/medium -> numpy.dot'
            )

    # Правила 11-12
    if purpose == 'analyze':
        if is_sparse:
            recommendations.append(
                'Анализ как разреженной матрицы (scipy.sparse)'
            )
            applied_rules.append(
                'Правило 11: цель analyze, density < 0.5 -> scipy.sparse'
            )
        else:
            recommendations.append(
                'Анализ как плотной матрицы (numpy): ранг, определитель, норма'
            )
            applied_rules.append(
                'Правило 12: цель analyze, density >= 0.5 -> numpy'
            )

    # Правило 13
    if not recommendations:
        recommendations.append('Стандартная обработка: numpy')
        applied_rules.append(
            'Правило 13: отклонений не выявлено -> numpy'
        )

    return recommendations, applied_rules


def facts_from_matrix(matrix: list) -> dict:
    """Вывод фактов из реальной матрицы, сохранённой в ЛР №5."""
    rows = len(matrix)
    cols = len(matrix[0]) if rows else 0
    total = rows * cols
    nonzero = sum(1 for row in matrix for value in row if value != 0)
    density = round(nonzero / total, 2) if total else 0.0

    has_complex = any(isinstance(v, complex) for row in matrix for v in row)
    has_float = any(isinstance(v, float) for row in matrix for v in row)
    element_type = (
        'complex' if has_complex else ('float' if has_float else 'int')
    )

    is_symmetric = rows == cols and all(
        matrix[i][j] == matrix[j][i]
        for i in range(rows) for j in range(cols)
    )
    return {
        'rows': rows,
        'cols': cols,
        'element_type': element_type,
        'density': density,
        'purpose': 'analyze',
        'is_symmetric': is_symmetric,
    }


def get_facts_from_json(json_path: str, task_id: int | None = None) -> dict:
    """Интеграция с ЛР №5: получение данных матрицы из JSON-файла."""
    if not os.path.exists(json_path):
        print(f"Ошибка: Файл {json_path} не найден.")
        return None

    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Основной формат ЛР №5: {"matrix": [[...], ...]}
        if isinstance(data, dict) and 'matrix' in data:
            return facts_from_matrix(data['matrix'])

        # Дополнительный формат: список задач с идентификаторами
        tasks = data if isinstance(data, list) else data.get('tasks', [])
        for task in tasks:
            if task.get('id') == task_id:
                return {
                    'rows': task.get('rows', 0),
                    'cols': task.get('cols', 0),
                    'element_type': task.get('element_type', 'float'),
                    'density': task.get('density', 1.0),
                    'purpose': task.get('purpose', 'analyze'),
                    'is_symmetric': task.get('is_symmetric', False)
                }
        print(f"Задача с ID {task_id} не найдена в JSON.")
        return None
    except Exception as e:
        print(f"Ошибка чтения JSON: {e}")
        return None


if __name__ == '__main__':
    print(
        '=== Экспертная система: Выбор метода обработки матрицы '
        '(Уровень 2) ==='
    )
    print('1. Ввести данные вручную')
    print('2. Загрузить данные из файла src/matrix_data.json (ЛР №5)')
    choice = input('Выберите режим (1 или 2): ').strip()

    current_facts = None

    if choice == '1':
        current_facts = {
            'rows': int(input('Число строк: ')),
            'cols': int(input('Число столбцов: ')),
            'element_type': input(
                'Тип элементов (int/float/complex): '
            ).strip().lower(),
            'density': float(
                input('Доля ненулевых элементов (0..1): ')
            ),
            'purpose': input(
                'Цель (solve/eigen/multiply/analyze): '
            ).strip().lower(),
        }
        if current_facts['rows'] == current_facts['cols']:
            ans = input('Матрица симметрична? (y/n): ').strip().lower()
            current_facts['is_symmetric'] = (ans == 'y')

    elif choice == '2':
        # Ищем файл в той же папке, где лежит скрипт (src/)
        json_path = os.path.join(os.path.dirname(__file__), 'matrix_data.json')
        current_facts = get_facts_from_json(json_path)
        if not current_facts:
            exit(1)
        print('\nФакты, полученные из файла ЛР №5:')
        for key, value in current_facts.items():
            print(f'  {key} = {value}')
    else:
        print("Неверный выбор.")
        exit(1)

    # Запуск механизма вывода
    result, explanation = run_expert_system(current_facts)

    print('\n--- Рекомендация системы ---')
    for item in result:
        print('->', item)

    print('\n--- Объяснение вывода (цепочка правил) ---')
    for step in explanation:
        print('*', step)
