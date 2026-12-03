import json
from models import init_db, get_session, User, Matrix, Operation

def run():
    print("Инициализация БД...")
    init_db()
    session = get_session()

    # 1. Создаем пользователя (WRITE)
    user = User(username="student_ivanov")
    session.add(user)
    session.commit()
    print(f"Добавлен пользователь: {user.username}")

    # 2. Сохраняем матрицу (WRITE)
    matrix_data = [[1, 2], [3, 4]]
    matrix = Matrix(name="Матрица А", data=json.dumps(matrix_data), user_id=user.id)
    session.add(matrix)
    session.commit()
    print(f"Сохранена матрица ID: {matrix.id}")

    # 3. Сохраняем операцию (WRITE)
    transposed_data = [[1, 3], [2, 4]]
    operation = Operation(
        operation_type="transpose", 
        result_data=json.dumps(transposed_data),
        matrix1_id=matrix.id
    )
    session.add(operation)
    session.commit()
    print(f"Сохранена операция ID: {operation.id}")

    # 4. Читаем данные из БД (READ)
    print("\n--- Чтение из БД ---")
    saved_matrix = session.query(Matrix).first()
    print(f"Прочитана матрица: {saved_matrix.name} -> {saved_matrix.data}")
    
    saved_op = session.query(Operation).first()
    print(f"Прочитана операция: {saved_op.operation_type} -> {saved_op.result_data}")
    
    session.close()

if __name__ == "__main__":
    run()