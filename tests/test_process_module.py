import pytest
import json
import os
from src.process_module import transpose_matrix, load_matrix_from_json

class TestTransposeMatrix:
    def test_transpose_square(self):
        # Класс: квадратная матрица
        matrix = [[1, 2], [3, 4]]
        expected = [[1, 3], [2, 4]]
        assert transpose_matrix(matrix) == expected

    def test_transpose_rectangular(self):
        # Класс: прямоугольная матрица
        matrix = [[1, 2, 3], [4, 5, 6]]
        expected = [[1, 4], [2, 5], [3, 6]]
        assert transpose_matrix(matrix) == expected

    def test_transpose_empty(self):
        # Граница: пустая матрица (по вашему коду должна вернуть [])
        assert transpose_matrix([]) == []

    def test_transpose_single_element(self):
        # Граница: матрица 1x1
        assert transpose_matrix([[5]]) == [[5]]


class TestLoadMatrixFromJson:
    def test_load_valid_json(self, tmp_path):
        # Создаем временный файл с правильным JSON
        test_file = tmp_path / "valid_matrix.json"
        test_data = {"matrix": [[1, 2], [3, 4]]}
        
        with open(test_file, 'w', encoding='utf-8') as f:
            json.dump(test_data, f)
            
        result = load_matrix_from_json(str(test_file))
        assert result == [[1, 2], [3, 4]]

    def test_load_non_existent_file(self):
        # Проверка на исключение FileNotFoundError
        with pytest.raises(FileNotFoundError):
            load_matrix_from_json("non_existent_file_123.json")