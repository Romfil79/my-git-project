from flask import Flask, request, jsonify, render_template_string, redirect, url_for
import json
import sys
import os

# Добавляем пути, чтобы импортировать модули из папки src
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))
sys.path.append(os.path.join(os.path.dirname(__file__), 'database'))

# Импортируем наши функции (из ЛР4) и модели БД (из ЛР5 Уровень 1)
try:
    from process_module import transpose_matrix
    from models import init_db, get_session, User, Matrix, Operation
except ImportError as e:
    print(f"Ошибка импорта: {e}. Проверьте структуру папок.")

app = Flask(__name__)

# Инициализируем БД при запуске
init_db()

# --- ИНТЕЛЛЕКТУАЛЬНЫЙ ИНТЕРФЕЙС (Веб-форма) ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Система обработки матриц</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        .container { max-width: 800px; margin: auto; }
        textarea { width: 100%; height: 100px; margin-bottom: 10px; }
        .history { margin-top: 30px; border-top: 2px solid #ccc; padding-top: 20px; }
        .op-item { background: #f9f9f9; padding: 10px; margin-bottom: 10px; border-left: 4px solid #007bff; }
    </style>
</head>
<body>
    <div class="container">
        <h1>Транспонирование матриц</h1>
        <form method="POST" action="/api/transpose">
            <label>Введите матрицу (в формате JSON):</label><br>
            <textarea name="matrix" placeholder="Пример: [[1, 2], [3, 4]]">[[1, 2], [3, 4]]</textarea><br>
            <button type="submit">Отправить на обработку</button>
        </form>

        <div class="history">
            <h2>История операций (умный интерфейс)</h2>
            {% if operations %}
                {% for op in operations %}
                    <div class="op-item">
                        <strong>ID Операции:</strong> {{ op.id }} <br>
                        <strong>Тип:</strong> {{ op.operation_type }} <br>
                        <strong>Результат:</strong> <code>{{ op.result_data }}</code>
                    </div>
                {% endfor %}
            {% else %}
                <p>История пуста.</p>
            {% endif %}
        </div>
    </div>
</body>
</html>
"""

@app.route('/', methods=['GET'])
def index():
    """Главная страница с веб-формой (Интеллектуальный интерфейс)."""
    session = get_session()
    operations = session.query(Operation).order_by(Operation.id.desc()).all()
    session.close()
    return render_template_string(HTML_TEMPLATE, operations=operations)


# --- REST API ---

@app.route('/api/transpose', methods=['POST'])
def api_transpose():
    """
    POST-запрос. Принимает матрицу, транспонирует, сохраняет в БД.
    Поддерживает как JSON (для API), так и Form Data (для веб-формы).
    """
    # Определяем, откуда пришли данные
    if request.is_json:
        data = request.json.get('matrix')
    else:
        raw_data = request.form.get('matrix')
        try:
            data = json.loads(raw_data)
        except:
            return "Ошибка: неверный формат JSON", 400

    if not data:
        return jsonify({"error": "Матрица не передана"}), 400

    try:
        # 1. Транспонируем (используем модуль из ЛР4)
        result = transpose_matrix(data)

        # 2. Сохраняем в БД (используем модели из ЛР5)
        session = get_session()
        
        # (Опционально: создаем тестового пользователя, если его нет)
        user = session.query(User).first()
        if not user:
            user = User(username="web_user")
            session.add(user)
            session.commit()

        # Сохраняем исходную матрицу
        new_matrix = Matrix(data=json.dumps(data), user_id=user.id)
        session.add(new_matrix)
        session.commit()

        # Сохраняем операцию
        new_op = Operation(
            operation_type="transpose",
            result_data=json.dumps(result),
            matrix1_id=new_matrix.id
        )
        session.add(new_op)
        session.commit()
        session.close()

        # Если запрос из браузера (форма), перезагружаем страницу
        if not request.is_json:
            return redirect(url_for('index'))

        # Если это API-запрос, возвращаем JSON
        return jsonify({
            "status": "success",
            "original": data,
            "result": result
        }), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)