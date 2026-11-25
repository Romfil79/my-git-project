import random

A = [[round(random.uniform(1.0, 10.0), 2) for _ in range(6)] for _ in range(6)]

print("Исходная матрица A(6, 6):")
for row in A:
    print(row)
print("-" * 50)

# Заданный номер строки и столбца (n=3).
# В Python это индекс 2.
n = 3
idx = n - 1

# 2. Преобразуем матрицу:
# Меняем местами элементы 3-й строки и 3-го столбца
for i in range(6):
    if i != idx:
        A[idx][i], A[i][idx] = A[i][idx], A[idx][i]

print(f"Преобразованная матрица (строка {n} стала столбцом, столбец {n} стал строкой):")
for row in A:
    print(row)
