import json
import os
from unittest.mock import patch
from src.input_module import save_matrix_to_json, get_matrix_from_user


class TestSaveMatrixToJson:
    def test_save_and_read_json(self, tmp_path):
        test_file = tmp_path / "test_matrix.json"
        matrix = [[1.0, 2.0], [3.0, 4.0]]

        save_matrix_to_json(matrix, str(test_file))

        assert os.path.exists(test_file)

        with open(test_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        assert data == {"matrix": matrix}


def test_get_matrix_from_user_mocked():
    # Имитируем ввод пользователя
    with patch("builtins.input", side_effect=["1 2", "3 4"]):
        result = get_matrix_from_user(2, 2)
        assert result == [[1.0, 2.0], [3.0, 4.0]]
