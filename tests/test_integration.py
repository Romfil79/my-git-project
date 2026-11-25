from src.process_module import transpose_matrix
from src.output_module import print_matrix


def test_integration_transpose_and_print(capsys):
    """
    Интеграционный тест: транспонирование -> вывод в консоль.
    Проверяем, что модули корректно передают данные друг другу.
    """
    # 1. Входные данные
    original = [[1, 2], [3, 4]]

    # 2. Обработка (process_module)
    transposed = transpose_matrix(original)

    # 3. Вывод (output_module)
    print_matrix(transposed, title="Интеграция")

    # 4. Проверка перехваченного вывода
    captured = capsys.readouterr()

    # Ожидаем, что в выводе есть результаты транспонирования (1 и 3 в первой строке)
    assert "--- Интеграция ---" in captured.out
    assert "     1" in captured.out
    assert "     3" in captured.out
