import pytest
import json
import os
from src.input_module import save_matrix_to_json

class TestSaveMatrixToJson:
    def test_save_and_read_json(self, tmp_path):
        # Создаем временный файл для теста (чтобы не засорять проект)
        test_file = tmp_path / "test_matrix.json"
        matrix = [[1.0, 2.0], [3.0, 4.0]]
        
        # Вызываем вашу функцию
        save_matrix_to_json(matrix, str(test_file))
        
        # Проверяем, что файл создался и данные в нем верные
        assert os.path.exists(test_file)
        
        with open(test_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        assert data == {"matrix": matrix}