from src.output_module import print_matrix


class TestPrintMatrix:
    """
    Тестирование модуля вывода (output_module).
    Применяется метод «белого ящика»: покрытие решений (isinstance float/int).
    """

    def test_print_valid_float_matrix(self, capsys):
        # Ветвь True: матрица с float числами
        matrix = [[1.5, 2.0], [3.14, 4.0]]
        print_matrix(matrix, title="Float Matrix")
        captured = capsys.readouterr()

        assert "--- Float Matrix ---" in captured.out
        assert "  1.50" in captured.out

    def test_print_valid_int_matrix(self, capsys):
        # Ветвь False: матрица с int числами
        matrix = [[1, 2], [3, 4]]
        print_matrix(matrix)
        captured = capsys.readouterr()

        assert "--- Матрица ---" in captured.out
        assert "     1" in captured.out

    def test_print_empty_matrix(self, capsys):
        # Граница: пустая матрица
        print_matrix([])
        captured = capsys.readouterr()
        assert "--- Матрица ---" in captured.out
        assert "-----------------" in captured.out

    def test_print_1x1_matrix(self, capsys):
        # Граница: матрица 1x1
        print_matrix([[9]], title="1x1")
        captured = capsys.readouterr()
        assert "--- 1x1 ---" in captured.out
        assert "     9" in captured.out
