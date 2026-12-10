
def classify_size(rows: int, cols: int) -> str:
    """Классификация размера матрицы."""
    n = max(rows, cols)
    if n <= 10:
        return 'small'
    elif n <= 100:
        return 'medium'
    else:
        return 'large'

def run_expert_system(facts: dict) -> tuple[list[str], list[str]]:
    """
    Механизм прямого вывода.
    Возвращает список рекомендаций и список сработавших правил.
    """
    recommendations = []
    applied_rules = []

    rows = facts.get('rows', 0)
    cols = facts.get('cols', 0)
    element_type = facts.get('element_type', 'float')
    purpose = facts.get('purpose', 'analyze')
    density = facts.get('density', 1.0)

    # Вычисление фактов
    is_square = (rows == cols)
    is_sparse = density < 0.5
    size_class = classify_size(rows, cols)

    # Правило 1: Проверка корректности
    if rows < 1 or cols < 1:
        recommendations.append('ОШИБКА: некорректный размер матрицы')
        applied_rules.append('Правило 1: rows < 1 или cols < 1 -> ошибка ввода')
        return recommendations, applied_rules

    # Правило 2: Комплексные числа
    if element_type == 'complex':
        recommendations.append('Использовать numpy.linalg / sympy (комплексные числа)')
        applied_rules.append('Правило 2: element_type == complex -> библиотечные методы')

    # Правило 3: Разреженная и большая
    if is_sparse and size_class == 'large':
        recommendations.append('Использовать разреженные структуры scipy.sparse')
        applied_rules.append('Правило 3: разреженная И большая -> scipy.sparse')

    # Правила 4-6: СЛАУ (solve)
    if purpose == 'solve':
        if is_square and size_class == 'small':
            recommendations.append('Метод Гаусса (прямой метод) или LU-разложение')
            applied_rules.append('Правило 4: solve, квадратная, small -> Гаусс/LU')
        elif is_square and size_class == 'medium':
            recommendations.append('LU-разложение или итерационный метод')
            applied_rules.append('Правило 5: solve, квадратная, medium -> LU/итерации')
        elif not is_square:
            recommendations.append('Метод наименьших квадратов (numpy.linalg.lstsq)')
            applied_rules.append('Правило 6: solve, неквадратная -> lstsq')

    # Правила 7-8: Собственные значения (eigen)
    if purpose == 'eigen':
        if is_square and facts.get('is_symmetric', False):
            recommendations.append('Использовать numpy.linalg.eigh (симметричная матрица)')
            applied_rules.append('Правило 7: eigen, симметричная -> eigh')
        else:
            recommendations.append('Использовать numpy.linalg.eig (общий случай)')
            applied_rules.append('Правило 8: eigen, несимметричная/неквадратная -> eig')

    # Правила 9-10: Умножение (multiply)
    if purpose == 'multiply':
        if size_class == 'large':
            recommendations.append('Алгоритм Штрассена или numpy.dot (большая матрица)')
            applied_rules.append('Правило 9: multiply, large -> Штрассен/numpy.dot')
        else:
            recommendations.append('Стандартное матричное умножение (numpy.dot)')
            applied_rules.append('Правило 10: multiply, small/medium -> numpy.dot')

    # Правила 11-12: Анализ (analyze)
    if purpose == 'analyze':
        if is_sparse:
            recommendations.append('Анализ как разреженной матрицы (scipy.sparse)')
            applied_rules.append('Правило 11: analyze, density < 0.5 -> scipy.sparse')
        else:
            recommendations.append('Анализ как плотной матрицы (numpy): ранг, определитель, норма')
            applied_rules.append('Правило 12: analyze, density >= 0.5 -> numpy')

    # Правило 13: По умолчанию
    if not recommendations:
        recommendations.append('Стандартная обработка: numpy')
        applied_rules.append('Правило 13: отклонений не выявлено -> numpy')

    return recommendations, applied_rules


if __name__ == '__main__':
    print('=== Экспертная система: Выбор метода обработки матрицы ===')
    
    # Ввод фактов
    current_facts = {
        'rows': int(input('Число строк матрицы: ')),
        'cols': int(input('Число столбцов матрицы: ')),
        'element_type': input('Тип элементов (int/float/complex): ').strip().lower(),
        'density': float(input('Доля ненулевых элементов (0..1): ')),
        'purpose': input('Цель (solve/eigen/multiply/analyze): ').strip().lower(),
    }
    
    if current_facts['rows'] == current_facts['cols']:
        ans = input('Матрица симметрична? (y/n): ').strip().lower()
        current_facts['is_symmetric'] = (ans == 'y')
    else:
        current_facts['is_symmetric'] = False

    # Запуск механизма вывода
    result, explanation = run_expert_system(current_facts)

    # Вывод результатов
    print('\n--- Рекомендация системы ---')
    for item in result:
        print('->', item)

    print('\n--- Объяснение вывода (цепочка правил) ---')
    for step in explanation:
        print('*', step)