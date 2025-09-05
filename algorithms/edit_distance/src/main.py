# Основная функция для вычисления стоимости редактирования строк (без путей)
def edit_distance(cost_replace, cost_insert, cost_delete, A, B):
    # Замену можно эмулировать удалением и вставкой — оптимизируем
    cost_replace = min(cost_replace, cost_insert + cost_delete)

    n = len(A)
    m = len(B)
    
    # Инициализация таблицы динамического программирования
    dp = [[0] * (m + 1) for _ in range(n + 1)]

    # Заполнение первой колонки — превращение A[0:i] в пустую строку (удаления)
    for i in range(1, n + 1):
        dp[i][0] = i * cost_delete
        print(f"dp[{i}][0] (delete): {dp[i][0]}")

    # Заполнение первой строки — превращение пустой строки в B[0:j] (вставки)
    for j in range(1, m + 1):
        dp[0][j] = j * cost_insert
        print(f"dp[0][{j}] (insert): {dp[0][j]}")

    # Основной цикл: по всем подстрокам A и B
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if A[i - 1] == B[j - 1]:
                # Символы совпадают — стоимость замены не увеличивается
                temp_cost_replace = 0
                print(f"dp[{i}][{j}] (Match '{A[i-1]}' == '{B[j-1]}')")
            else:
                temp_cost_replace = cost_replace
                
            replace = dp[i - 1][j - 1] + temp_cost_replace
            insert = dp[i][j - 1] + cost_insert
            delete = dp[i - 1][j] + cost_delete
            dp[i][j] = min(replace, insert, delete)
            print(f"dp[{i}][{j}] (Replace/Delete/Insert '{A[i-1]}' → '{B[j-1]}'):")
            print(f"  Replace: {replace}, Insert: {insert}, Delete: {delete} => dp[{i}][{j}] = {dp[i][j]}")

    # Финальная таблица
    print("\nFinal dp table:")
    for row in dp:
        print(" ".join(f"{cell:3}" for cell in row))

    return dp[n][m]

# Расширенная версия: вычисление всех оптимальных путей редактирования
def edit_distance_with_all_operations(cost_replace, cost_insert, cost_delete, A, B):
    cost_replace = min(cost_replace, cost_insert + cost_delete)

    n, m = len(A), len(B)
    
    # Таблица стоимости операций
    dp = [[float('inf')] * (m + 1) for _ in range(n + 1)]
    # Таблица путей (последовательностей операций)
    paths = [[[] for _ in range(m + 1)] for _ in range(n + 1)]

    dp[0][0] = 0
    paths[0][0] = [""]

    # Цикл по всем ячейкам таблицы dp
    for i in range(n + 1):
        for j in range(m + 1):
            # Операция удаления
            if i > 0:
                cost = dp[i - 1][j] + cost_delete
                print(f"Check delete at dp[{i}][{j}] (delete '{A[i-1]}'):")
                print(f"  dp[{i-1}][{j}] + delete cost ({cost_delete}) = {cost}")
                if cost < dp[i][j]:
                    dp[i][j] = cost
                    paths[i][j] = [p + "D" for p in paths[i - 1][j]]
                    print(f"  Updated dp[{i}][{j}] = {dp[i][j]} with path D")
                elif cost == dp[i][j]:
                    paths[i][j] += [p + "D" for p in paths[i - 1][j]]
                    print(f"  Same cost, added path D")

            # Операция вставки
            if j > 0:
                cost = dp[i][j - 1] + cost_insert
                print(f"Check insert at dp[{i}][{j}] (insert '{B[j-1]}'):")
                print(f"  dp[{i}][{j-1}] + insert cost ({cost_insert}) = {cost}")
                if cost < dp[i][j]:
                    dp[i][j] = cost
                    paths[i][j] = [p + "I" for p in paths[i][j - 1]]
                    print(f"  Updated dp[{i}][{j}] = {dp[i][j]} with path I")
                elif cost == dp[i][j]:
                    paths[i][j] += [p + "I" for p in paths[i][j - 1]]
                    print(f"  Same cost, added path I")

            # Операция замены или совпадения
            if i > 0 and j > 0:
                if A[i - 1] == B[j - 1]:
                    cost = dp[i - 1][j - 1]
                    print(f"Check match at dp[{i}][{j}] (match '{A[i-1]}' == '{B[j-1]}'):")
                    print(f"  dp[{i-1}][{j-1}] (match) = {cost}")
                    if cost < dp[i][j]:
                        dp[i][j] = cost
                        paths[i][j] = [p + "M" for p in paths[i - 1][j - 1]]
                        print(f"  Updated dp[{i}][{j}] = {dp[i][j]} with path M")
                    elif cost == dp[i][j]:
                        paths[i][j] += [p + "M" for p in paths[i - 1][j - 1]]
                        print(f"  Same cost, added path M")
                else:
                    cost = dp[i - 1][j - 1] + cost_replace
                    print(f"Check replace at dp[{i}][{j}] (replace '{A[i-1]}' → '{B[j-1]}'):")
                    print(f"  dp[{i-1}][{j-1}] + replace cost ({cost_replace}) = {cost}")
                    if cost < dp[i][j]:
                        dp[i][j] = cost
                        paths[i][j] = [p + "R" for p in paths[i - 1][j - 1]]
                        print(f"  Updated dp[{i}][{j}] = {dp[i][j]} with path R")
                    elif cost == dp[i][j]:
                        paths[i][j] += [p + "R" for p in paths[i - 1][j - 1]]
                        print(f"  Same cost, added path R")

    # Вывод окончательной таблицы
    print("\nFinal dp table with all operations:")
    for row in dp:
        print(" ".join(f"{cell if cell != float('inf') else 'inf':>4}" for cell in row))

    all_paths = paths[n][m]  # Все оптимальные пути

    # Демонстрация первого найденного пути
    demo_steps = []
    i, j = 0, 0
    result = list(A)
    example_path = all_paths[0]
    offset = 0

    print("\nStep-by-step demonstration:")
    for op in example_path:
        if op == 'M':
            demo_steps.append(f"Match '{A[i]}' → '{B[j]}', no change.")
            print(f"Match '{A[i]}' → '{B[j]}'")
            i += 1
            j += 1
        elif op == 'R':
            demo_steps.append(f"Replace '{A[i]}' with '{B[j]}'")
            print(f"Replace '{A[i]}' with '{B[j]}'")
            result[i + offset] = B[j]
            i += 1
            j += 1
        elif op == 'D':
            demo_steps.append(f"Delete '{A[i]}'")
            print(f"Delete '{A[i]}'")
            result.pop(i + offset)
            offset -= 1
            i += 1
        elif op == 'I':
            demo_steps.append(f"Insert '{B[j]}' at position {i + offset}")
            print(f"Insert '{B[j]}' at position {i + offset}")
            result.insert(i + offset, B[j])
            offset += 1
            j += 1

    final_result = ''.join(result)
    return all_paths, demo_steps, final_result

# Упрощённая версия с равными стоимостями операций
def levenshtein_distance(S, T):
    cost_insert = 1
    cost_delete = 1
    cost_replace = 1
    return edit_distance(cost_replace, cost_insert, cost_delete, S, T)

# Автоматические тесты
def tests():
    result = edit_distance(1, 1, 1, "kitten", "sitting")
    assert result == 3, f"Test failed: expected 3, got {result}"

    result = edit_distance(1, 1, 1, "flaw", "lawn")
    assert result == 2, f"Test failed: expected 2, got {result}"

    all_paths, steps, result = edit_distance_with_all_operations(1, 1, 1, "kitten", "sitting")
    assert result == "sitting", f"Test failed: expected 'sitting', got {result}"
    assert len(all_paths) == 1, f"Test failed: expected 1 path, got {len(all_paths)}"
    assert len(steps) == 7, f"Test failed: expected 7 steps, got {len(steps)}"

    all_paths, steps, result = edit_distance_with_all_operations(1, 1, 1, "flaw", "lawn")
    assert result == "lawn", f"Test failed: expected 'lawn', got {result}"
    assert len(all_paths) == 1, f"Test failed: expected 1 path, got {len(all_paths)}"
    assert len(steps) == 5, f"Test failed: expected 5 steps, got {len(steps)}"

    result = levenshtein_distance("kitten", "sitting")
    assert result == 3, f"Test failed: expected 3, got {result}"

    result = levenshtein_distance("flaw", "lawn")
    assert result == 2, f"Test failed: expected 2, got {result}"

    print("All tests passed!")

# Интерфейс пользователя
choice = input('Run tests? (y/n): ')
if(choice == 'y'): tests()

choice = int(input('''Choose a function:
1) Edit distance (cost only)
2) All optimal edit sequences + step-by-step demonstration
3) Levenshtein distance (all costs = 1)\nYour choice: '''))

if choice == 1:
    cost_replace, cost_insert, cost_delete = map(int, input('Enter operation costs (replace insert delete): ').split())
    A = input('Enter source string: ').strip()
    B = input('Enter target string: ').strip()
    print("\nMinimum edit distance cost:", edit_distance(cost_replace, cost_insert, cost_delete, A, B))

elif choice == 2:
    cost_replace, cost_insert, cost_delete = map(int, input('Enter operation costs (replace insert delete): ').split())
    A = input('Enter source string: ').strip()
    B = input('Enter target string: ').strip()
    
    all_paths, steps, result = edit_distance_with_all_operations(cost_replace, cost_insert, cost_delete, A, B)

    print(f"\nAll optimal edit sequences (total {len(all_paths)}):")
    for p in all_paths:
        print(p)

    print("\nDemonstration of one optimal sequence:")
    for s in steps:
        print(" -", s)

    print(f"\nFinal result after applying edits: {result}")

elif choice == 3:
    S = input('Enter source string: ').strip()
    T = input('Enter target string: ').strip()
    print("\nLevenshtein distance:", levenshtein_distance(S, T))

else:
    print("Invalid option number.")