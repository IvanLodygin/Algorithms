from collections import deque, defaultdict

# Класс для узла префиксного дерева (Trie)
class TrieNode:
    _id = 0  # Счетчик уникальных идентификаторов узлов
    __slots__ = ['children', 'fail', 'output', 'id']  # Определение атрибутов узлов, чтобы сэкономить память
    def __init__(self):
        self.children = dict()  # Словарь для хранения дочерних узлов
        self.fail = None  # Ссылка на "неудачный" узел (поиск неудачи)
        self.output = set()  # Множество идентификаторов паттернов, завершившихся в этом узле
        self.id = TrieNode._id  # Уникальный идентификатор узла
        TrieNode._id += 1  # Увеличиваем счетчик для следующих узлов

    def __repr__(self):
        return f"[Trie#{self.id} ch={list(self.children.keys())} out={self.output} fail={self.fail.id if self.fail else 'root'}]"

# Строим префиксное дерево (Trie) на основе списка паттернов
def build_trie(patterns, debug=False):
    TrieNode._id = 0  # Сброс идентификаторов перед началом построения дерева
    root = TrieNode()  # Создаем корневой узел
    for idx, pattern in enumerate(patterns, 1):  # Проходим по всем паттернам
        if debug: print(f"\nAdding pattern {idx}: '{pattern}'")
        node = root  # Начинаем с корня
        for char in pattern:  # Проходим по символам паттерна
            if char not in node.children:  # Если такого символа еще нет
                node.children[char] = TrieNode()  # Создаем новый узел
                if debug: print(f"  Created node {node.children[char]}")
            node = node.children[char]  # Переходим к следующему узлу
        node.output.add(idx)  # Добавляем идентификатор паттерна к выходным данным
        if debug: print(f"  Pattern ends at node {node}")
    return root  # Возвращаем корень дерева

# Строим ссылки неудач для каждого узла
def build_failure_links(root, debug=False):
    queue = deque()  # Очередь для обработки узлов на уровне
    root.fail = root  # У корня неудачная ссылка на сам корень
    for child in root.children.values():  # Для каждого дочернего узла корня
        child.fail = root  # Устанавливаем ссылку неудачи на корень
        queue.append(child)  # Добавляем в очередь

    # Основной цикл обработки очереди
    while queue:
        current = queue.popleft()  # Извлекаем узел из очереди
        if debug: print(f"\nProcessing node {current}")

        # Для каждого дочернего узла текущего узла
        for char, child in current.children.items():
            fail_node = current.fail  # Начинаем с ссылки неудачи текущего узла
            # Ищем первый узел, в котором существует переход по символу
            while fail_node != root and char not in fail_node.children:
                fail_node = fail_node.fail  # Идем по ссылке неудачи
            child.fail = fail_node.children.get(char, root)  # Устанавливаем ссылку неудачи
            child.output.update(child.fail.output)  # Наследуем выходные данные от родителя неудачи
            if debug: 
                fail_info = f"{child.fail.id}" if child.fail != root else "root"
                print(f"  Setting fail link [{char}]: {child.id} → {fail_info}")
            
            queue.append(child)  # Добавляем дочерний узел в очередь для дальнейшей обработки
    return root

# Вычисляем максимальную длину цепочки неудач в автомате с подстановкой подстановочного знака
def compute_fail_chain_wildcard(root, debug=False):
    max_fail_chain = 0  # Изначально максимальная длина цепочки неудач равна 0

    queue = deque([root])  # Начинаем с корня

    while queue:
        node = queue.popleft()  # Извлекаем узел из очереди

        fail_chain_length = 0  # Длина цепочки неудач для текущего узла
        temp = node
        path = []  # Путь цепочки неудач

        if debug:
            print(f"\n[Wildcard] Start node {node.id}")
        
        # Проходим по цепочке неудач, двигаясь вверх по дереву
        while temp != root:
            path.append(f"{temp.id} (fail -> {temp.fail.id if temp.fail else 'root'})")
            fail_chain_length += 1
            temp = temp.fail  # Двигаемся по ссылке неудачи

        if debug:
            print(f"  Fail path: {' -> '.join(path[::-1]) if path else 'Already at root'}")
            print(f"  Fail chain length = {fail_chain_length}")

        # Обновляем максимальную длину цепочки неудач, если нужно
        if fail_chain_length > max_fail_chain and debug:
            print(f"  [!] New maximum fail chain length: {fail_chain_length}")

        max_fail_chain = max(max_fail_chain, fail_chain_length)  # Обновляем максимальную длину

        # Обрабатываем дочерние узлы текущего узла
        for child in node.children.values():
            queue.append(child)

    if debug:
        print(f"\n[Result] Maximum fail chain length in wildcard automaton: {max_fail_chain}")
    return max_fail_chain  # Возвращаем максимальную длину цепочки неудач

# Вычисляем максимальную длину цепочек неудач и выходных данных в автомате Aho-Corasick
def compute_fail_and_output_chains(root, debug=False):
    max_fail_chain = 0  # Максимальная длина цепочки неудач
    max_output_chain = 0  # Максимальная длина цепочки выходных данных

    queue = deque([root])  # Начинаем с корня

    while queue:
        node = queue.popleft()  # Извлекаем узел из очереди

        fail_chain_length = 0  # Длина цепочки неудач
        temp = node
        fail_path = []  # Путь цепочки неудач

        if debug:
            print(f"\n[Aho-Corasick] Start node {node.id}")

        # Проходим по цепочке неудач
        while temp != root:
            fail_path.append(f"{temp.id} (fail -> {temp.fail.id if temp.fail else 'root'})")
            fail_chain_length += 1
            temp = temp.fail

        if debug:
            print(f"  Fail path: {' -> '.join(fail_path[::-1]) if fail_path else 'Already at root'}")
            print(f"  Fail chain length = {fail_chain_length}")

        # Обновляем максимальную длину цепочки неудач, если нужно
        if fail_chain_length > max_fail_chain and debug:
            print(f"  [!] New maximum fail chain length: {fail_chain_length}")

        max_fail_chain = max(max_fail_chain, fail_chain_length)

        output_chain_length = 0  # Длина цепочки выходных данных
        temp = node
        output_path = []  # Путь цепочки выходных данных

        # Проходим по цепочке выходных данных
        while temp != root:
            if temp.output:
                output_chain_length += 1
                output_path.append(f"{temp.id} (outputs: {temp.output})")
            temp = temp.fail

        if debug:
            if output_path:
                print(f"  Output path (only nodes with outputs): {' -> '.join(output_path[::-1])}")
            else:
                print("  No outputs along the fail path.")
            print(f"  Output chain length = {output_chain_length}")

        # Обновляем максимальную длину цепочки выходных данных
        if output_chain_length > max_output_chain and debug:
            print(f"  [!] New maximum output chain length: {output_chain_length}")

        max_output_chain = max(max_output_chain, output_chain_length)

        # Обрабатываем дочерние узлы текущего узла
        for child in node.children.values():
            queue.append(child)

    if debug:
        print(f"\n[Result] Maximum fail chain length in Aho-Corasick automaton: {max_fail_chain}")
        print(f"[Result] Maximum output chain length in Aho-Corasick automaton: {max_output_chain}")

    return max_fail_chain, max_output_chain  # Возвращаем максимальные длины цепочек неудач и выходных данных

# Основная функция поиска Aho-Corasick
def aho_corasick_search(text, patterns, debug=False):
    root = build_trie(patterns, debug)  # Строим префиксное дерево
    root = build_failure_links(root, debug)  # Строим ссылки неудач

    max_fail_chain, max_output_chain = compute_fail_and_output_chains(root, debug)  # Вычисляем цепочки неудач и выходных данных
    print(f"Max fail link chain length: {max_fail_chain}")
    print(f"Max output link chain length: {max_output_chain}")

    matches = []  # Список для хранения найденных совпадений
    current = root  # Начинаем с корня
    for i, char in enumerate(text, 1):  # Проходим по каждому символу текста
        if debug:
            print(f"\nProcessing text char '{char}' at position {i}")
        while current != root and char not in current.children:  # Ищем соответствующий узел
            if debug:
                print(f"  Following fail link from {current} to {current.fail}")
            current = current.fail
        if char in current.children:  # Если переход существует, двигаемся дальше
            current = current.children[char]
            if debug:
                print(f"  Moved to node {current}")
        else:
            if debug:
                print("  No transition, stay at root")
        
        if current.output:  # Если в узле есть выходные данные, сохраняем совпадение
            if debug:
                print(f"  Output patterns: {current.output}")
            for pattern_id in current.output:
                start = i - len(patterns[pattern_id - 1]) + 1
                matches.append((start, pattern_id))  # Добавляем результат

    return sorted(matches)  # Возвращаем отсортированный список совпадений

# Класс для узла с подстановочными знаками (Wildcard)
class WildcardNode:
    _id = 0  # Счетчик идентификаторов
    __slots__ = ['children', 'positions', 'fail', 'id']  # Определяем атрибуты для узлов
    def __init__(self):
        self.children = dict()  # Дочерние узлы
        self.positions = list()  # Список позиций для подстановочных знаков
        self.fail = None  # Ссылка на узел для неудачи
        self.id = WildcardNode._id  # Уникальный идентификатор
        WildcardNode._id += 1  # Увеличиваем счетчик

    def __repr__(self):
        return f"[Wild#{self.id} ch={list(self.children.keys())} pos={self.positions} fail={self.fail.id if self.fail else 'root'}]"

# Строим автомат с подстановочными знаками для поиска подстрок
def build_wildcard_automaton(pattern, wildcard, debug=False):
    WildcardNode._id = 0  # Сброс идентификаторов
    required = [(j, c) for j, c in enumerate(pattern) if c != wildcard]  # Индексы символов, которые не являются подстановочными знаками
    
    if debug:
        print("\nBuilding automaton for pattern:")
        print(f"Pattern: {pattern} (wildcard: '{wildcard}')")
        print(f"Key positions: {required}")

    if not required:  # Если нет символов, отличных от подстановочного знака
        if debug: print("No key characters!")
        return None

    root = WildcardNode()  # Создаем корневой узел для автомата
    char_map = defaultdict(list)  # Карта символов и их позиций
    for j, c in required:  # Проходим по всем ключевым символам
        char_map[c].append(j)

    # Строим дерево по ключевым символам
    for c, positions in char_map.items():
        if debug: print(f"\nAdding character '{c}' at positions {positions}")
        node = root
        if c not in node.children:
            node.children[c] = WildcardNode()
            if debug: print(f"  Created node {node.children[c]}")
        node = node.children[c]
        node.positions.extend(positions)  # Сохраняем позиции
        if debug: print(f"  Updated node {node}")

    queue = deque()  # Очередь для обработки узлов
    root.fail = root  # Ссылка неудачи у корня на сам корень
    for child in root.children.values():  # Устанавливаем ссылки неудачи для дочерних узлов
        child.fail = root
        queue.append(child)

    # Основной цикл для построения ссылок неудачи
    while queue:
        current = queue.popleft()  # Извлекаем узел
        if debug: print(f"\nProcessing node {current}")

        # Для каждого дочернего узла
        for char, child in current.children.items():
            fail_node = current.fail  # Начинаем с ссылки неудачи
            while fail_node != root and char not in fail_node.children:  # Ищем подходящий переход
                fail_node = fail_node.fail  # Двигаемся по ссылке неудачи
            child.fail = fail_node.children.get(char, root)  # Устанавливаем ссылку неудачи
            if debug:
                fail_info = f"{child.fail.id}" if child.fail != root else "root"
                print(f"  Setting fail link [{char}]: {child.id} → {fail_info}")
            
            queue.append(child)

    return root, len(pattern), required  # Возвращаем автомат и информацию о паттерне

# Функция для поиска с подстановочными знаками
def wildcard_search(text, pattern, wildcard, debug=False):
    automaton = build_wildcard_automaton(pattern, wildcard, debug)  # Строим автомат с подстановочными знаками
    if not automaton:
        return []  # Если автомат не построен, возвращаем пустой список

    root, pat_len, required = automaton  # Извлекаем информацию из автомата

    max_fail_chain = compute_fail_chain_wildcard(root, debug)  # Вычисляем максимальную длину цепочки неудач
    print(f"Max fail link chain length (wildcard): {max_fail_chain}")

    current = root  # Начинаем с корня
    checked = set()  # Множество проверенных позиций
    result = set()  # Множество для хранения результатов

    for pos, char in enumerate(text):  # Проходим по тексту
        if debug: print(f"\nPosition {pos}: character '{char}'")

        steps = 0  # Счетчик шагов по неудачным ссылкам
        while current != root and char not in current.children:  # Ищем подходящий переход
            if debug: 
                print(f"  Step {steps}: following fail link {current.id} → {current.fail.id}")
                steps += 1
            current = current.fail

        if char in current.children:  # Если переход существует, двигаемся дальше
            current = current.children[char]
            if debug: print(f"  Moved to node {current}")
        else:
            if debug: print("  No transition, stay at root")
            current = root  # Если нет перехода, возвращаемся в корень

        temp = current
        depth = 0
        while temp != root:  # Проходим по цепочке неудач
            if temp.positions:  # Если есть позиции, проверяем их
                if debug: print(f"  Depth {depth}: node {temp} has positions {temp.positions}")
                
                for j in temp.positions:  # Проходим по позициям
                    start = pos - j  # Вычисляем начальную позицию
                    if debug: print(f"    Checking start position {start} (j={j})")

                    if start < 0 or start + pat_len > len(text):  # Если выход за границы
                        if debug: print("      Out of bounds")
                        continue

                    if start in checked:  # Если уже проверяли эту позицию
                        if debug: print("      Already checked")
                        continue

                    checked.add(start)  # Добавляем в множество проверенных
                    valid = all(text[start+jj] == cc for jj, cc in required)  # Проверяем соответствие паттерну
                    
                    if debug:
                        substr = text[start:start+pat_len]
                        marks = "".join("ok" if text[start+jj] == cc else "false" 
                                      for jj, cc in required)
                        print(f"      Substring: {substr} Checks: {marks}")

                    if valid: 
                        result.add(start + 1)  # Добавляем результат
                        if debug: print("      Match found!")
            temp = temp.fail  # Переходим к родительскому узлу
            depth += 1

    return sorted(result)  # Возвращаем отсортированные результаты

def tests():
    # Тесты для Aho-Corasick поиска
    text = "ababcabcababc"
    patterns = ["ab", "abc", "bca"]
    
    expected = [
        (1, 1),  # "ab" at pos 1
        (3, 1),  # "ab" at pos 3
        (3, 2),  # "abc" at pos 3
        (4, 3),  # "bca" at pos 4
        (6, 1),  # "ab" at pos 6
        (6, 2),  # "abc" at pos 6
        (7, 3),  # "bca" at pos 7
        (9, 1),  # "ab" at pos 9
        (11, 1), # "ab" at pos 11
        (11, 2)  # "abc" at pos 11
    ]


    result = aho_corasick_search(text, patterns)
    assert result == expected, f"Aho-Corasick test failed! Expected {expected}, got {result}"

    # Тесты для Wildcard поиска
    text2 = "abcxabcdabxabcdabcdabcy"
    pattern = "abcdabcy"
    wildcard = 'x'

    # Поскольку в этом паттерне нет wildcard внутри, ожидаем полное совпадение
    expected_wildcard_result = [16]

    result_wild = wildcard_search(text2, pattern, wildcard)
    assert result_wild == expected_wildcard_result, f"Wildcard test failed! Expected {expected_wildcard_result}, got {result_wild}"

    # Теперь проверка с настоящими wildcard символами
    text3 = "abcde"
    pattern2 = "a?c?e"
    wildcard2 = '?'

    expected_wildcard_result2 = [1]  # Весь текст соответствует с '?'

    result_wild2 = wildcard_search(text3, pattern2, wildcard2)
    assert result_wild2 == expected_wildcard_result2, f"Wildcard '?' test failed! Expected {expected_wildcard_result2}, got {result_wild2}"

    print("All tests passed successfully!")

choice = input('Run tests? (y/n)')
if (choice == 'y'): tests()

while True:
    print("Choose mode (aho/wild/exit):")
    user_input = input()

    if user_input == "exit":
        break

    if user_input not in {"aho", "wild"}:
        print("Incorrect input!")
        continue

    print("Show detailed process? (1 for yes / 0 for no):")
    break_down_flag = int(input())

    if user_input == "aho":
        print("Input the text:")
        text = input()

        print("Input the number of patterns:")
        n = int(input())

        print("Input the patterns:")
        subs = []
        for _ in range(n):
            subs.append(input())

        result = aho_corasick_search(text, subs, break_down_flag)

        for pos, num in result:
            print(pos, num)

    elif user_input == "wild":
        print("Input the text:")
        text = input()

        print("Input the pattern:")
        sub = input()

        print("Input the wildcard character:")
        wild_card = input()

        result = wildcard_search(text, sub, wild_card, break_down_flag)

        for pos in result:
            print(pos)