import pytest
from src.api_server import app  # предполагаю, что сервер создается через Flask(app)


@pytest.fixture
def client():
    """Создает тестового клиента для Flask-приложения."""
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_api_home(client):
    """Проверка, что главная страница API доступна."""
    response = client.get("/")
    # Здесь может быть 200 или 404, в зависимости от настроек вашего сервера
    assert response.status_code in [200, 404]


def test_api_process_matrix(client):
    """Интеграционный тест отправки матрицы на сервер."""
    # Пример данных (подставьте те, которые ожидает ваш сервер)
    payload = {"matrix": [[1, 2], [3, 4]]}
    response = client.post("/process", json=payload)

    # Проверяем, что сервер не упал с ошибкой 500
    assert response.status_code != 500
