
def compute_prefix_function(pattern):
    # Вычисляет префикс-функцию для шаблона (pattern)
    m = len(pattern)
    pi = [0] * m  # Создаем массив для хранения значений префикс-функции
    j = 0  # Длина наибольшего префикса, который также является суффиксом
    print(f'Computing prefix function for pattern: {pattern}')
    
    for i in range(1, m):
        # Если символ не совпадает, откатываемся к предыдущему возможному префиксу
        while j > 0 and pattern[i] != pattern[j]:
            j = pi[j - 1]
        
        # Если символы совпадают, увеличиваем j
        if pattern[i] == pattern[j]:
            j += 1
        
        # Записываем значение в массив
        pi[i] = j
        print(f'pi[{i}] = {pi[i]}')
    
    print(f'Final prefix function: {pi}')
    return pi


def KMPsearch(text, pattern, cycle_shift=False):
    # Алгоритм Кнута-Морриса-Пратта для поиска подстроки в строке
    n = len(text)
    m = len(pattern)
    pi = compute_prefix_function(pattern)  # Вычисляем префикс-функцию
    j = 0  # Индекс символа в шаблоне
    
    if n == 0 or m == 0:
        return [-1]  # Если одна из строк пустая, поиск невозможен
    
    result = []  # Список индексов найденных вхождений
    print(f'Searching for pattern "{pattern}" in text "{text}"')
    
    for i in range(n):
        # Если символ не совпадает, откатываемся к предыдущему возможному префиксу
        while j > 0 and text[i] != pattern[j]:
            j = pi[j - 1]
        
        # Если символы совпадают, увеличиваем j
        if text[i] == pattern[j]:
            j += 1
        
        print(f'Checking text[{i}] = {text[i]}, j = {j}')
        
        # Если дошли до конца шаблона, нашли вхождение
        if j == m:
            print(f'Match found at index {i - m + 1}')
            result.append(i - m + 1)
            if cycle_shift:
                return result  # Если ищем циклический сдвиг, достаточно первого вхождения
            j = pi[j - 1]  # Переход к следующему возможному вхождению
    
    if not result:
        result.append(-1)  # Если ничего не нашли, возвращаем -1
    
    return result


def check_cyclic_shift(A, B):
    # Проверяет, является ли B циклическим сдвигом A
    if len(A) != len(B):
        return -1  # Разные длины строк — не могут быть циклическим сдвигом
    
    AA = A + A  # Дублируем строку A, чтобы учесть возможные циклические сдвиги
    print(f'Checking cyclic shift: A = {A}, B = {B}, AA = {AA}')
    return KMPsearch(AA, B, True)[0]  # Ищем B в удвоенной строке A


def tests():
    # Тесты для проверки работы функций
    assert compute_prefix_function("") == []
    assert compute_prefix_function("abcab") == [0, 0, 0, 1, 2]
    assert compute_prefix_function("aaaa") == [0, 1, 2, 3]
    assert compute_prefix_function("abc") == [0, 0, 0]
    assert compute_prefix_function("ababa") == [0, 0, 1, 2, 3]
    
    assert KMPsearch("", "aba") == [-1]
    assert KMPsearch("abaa", "") == [-1]
    assert KMPsearch("ababcababcab", "abc") == [2, 7]
    assert KMPsearch("aaaaaaaa", "aa") == [0, 1, 2, 3, 4, 5, 6]
    assert KMPsearch("abcabc", "abc") == [0, 3]
    assert KMPsearch("abcde", "xyz") == [-1]
    
    assert check_cyclic_shift("", "aba") == -1
    assert check_cyclic_shift("aba", "") == -1
    assert check_cyclic_shift("abcde", "cdeab") == 2
    assert check_cyclic_shift("abc", "bca") == 1
    assert check_cyclic_shift("abc", "abc") == 0
    assert check_cyclic_shift("abc", "xyz") == -1

    print("All tests passed")
    

# Запрос на выполнение тестов
choice = input('Do you want to run tests? (y/n): ')
if choice == 'y': 
    tests()

# Запрос выбора операции
choice = input('KMP search or check cycle shift? (K/C): ')

if choice == 'K':
    pattern = input('Input pattern: ')
    text = input('Input text: ')
    
    result = KMPsearch(text, pattern)
    print('Indexes of entry beginnings: ', end='')
    print(','.join(str(num) for num in result))
elif choice == 'C':
    A = input('Input first string: ')
    B = input('Input second string: ')
    
    result = check_cyclic_shift(A, B)
    print(f"First index of the beginning of the line: {result}")
else:
    print('Incorrect input')