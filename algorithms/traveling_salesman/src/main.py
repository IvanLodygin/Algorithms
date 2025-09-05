from math import inf


class TSPSolver:
    def __init__(self, costMatrix, start=None, debug=False):
        self.costMatrix = [row[:] for row in costMatrix]  # Копия матрицы стоимостей
        self.numCities = len(costMatrix)  # Количество городов
        self.start = start if start is not None else 0  # Стартовый город (по умолчанию 0)
        self.costCache = [[-1] * self.numCities for _ in range(1 << self.numCities)]  # Меморизация
        self.nextCityMap = [[-1] * self.numCities for _ in range(1 << self.numCities)]  # Следующий город в оптимальном пути
        self.debug = debug  # Флаг отладочного режима
        
    def getUnvisitedFromMask(self, mask):  # Получает из маски список непосещенных городов (для отладочного вывода)
        return [city for city in range(self.numCities) if not (mask & (1 << city))]

    
    def tsp(self, mask, last, depth=0):
        # Отступ, чтобы показывать уровень рекурсии в отладочнос выводе
        indent = "  " * depth

        if self.debug:
            print("\n" + indent + "=" * 40)
            print(f"{indent}УРОВЕНЬ РЕКУРСИИ: {depth}")
            print(f"{indent}[ШАГ tsp] Маска: {intToBitMask(mask, self.numCities)}, последний город: {last}")
            unvisited = self.getUnvisitedFromMask(mask)
            print(f"{indent}[ШАГ tsp] Ещё не посещены: {', '.join(str(x) for x in unvisited)}")

        # Если маска состоит из 1, все города посещены. Возвращаемся в стартовый город
        if mask == (1 << self.numCities) - 1:
            if self.debug:
                print(f"{indent}[ЗАВЕРШЕНИЕ] Все города посещены. Возвращаемся в {self.start}")
                print(f"{indent}[ЗАВЕРШЕНИЕ] Стоимость возврата: {self.costMatrix[last][self.start]}")
            return self.costMatrix[last][self.start]

        # Если для комбинации посещенных городов(маска) и последнего посещенного города
        # минимальная стоимость уже вычислена, возвращаем ее
        if self.costCache[mask][last] != -1:
            if self.debug:
                print(f"{indent}[ПАМЯТЬ] Используем сохранённое значение: {self.costCache[mask][last]}")
            return self.costCache[mask][last]

        minCost = inf
        bestNextCity = -1

        for city in range(self.numCities):
            # Пропускаем город, если он уже посещен
            if mask & (1 << city):
                if self.debug:
                    print(f"{indent}[ПРОПУСК] Город {city} уже посещён.")
                continue

            # Пропускаем город, если к нему нет пути
            if self.costMatrix[last][city] >= inf:
                if self.debug:
                    print(f"{indent}[ПРОПУСК] Нет маршрута из {last} в {city}.")
                continue

            # Отмечаем город в маске как посещенный
            newMask = mask | (1 << city)
            if self.debug:
                visited = [i for i in range(self.numCities) if mask & (1 << i)]
                path = " -> ".join(map(str, visited + [city]))
                print(f"{indent}---")
                print(f"{indent}[ПЕРЕХОД] Путь: {path}")
                print(f"{indent}[ПЕРЕХОД] Рассматриваем переход: {last} -> {city}, стоимость: {self.costMatrix[last][city]}")

            # currentPathCost хранит общую стоимость пути: стоимость перехода из текущего города last
            # в следующий город city + стоимость всего оставшегося пути после этого шага
            remainingCost = self.tsp(newMask, city, depth + 1)
            currentPathCost = self.costMatrix[last][city] + remainingCost

            if self.debug:
                print("\n" + indent + "=" * 40)
                print(f"{indent}УРОВЕНЬ РЕКУРСИИ: {depth}")
                print(f"{indent}[ОЦЕНКА] Стоимость: {self.costMatrix[last][city]} (переход {last}->{city}) + {remainingCost} (стоимость пути {city} -> {self.getUnvisitedFromMask(newMask) if self.getUnvisitedFromMask(newMask) else self.start}) = {currentPathCost}")
                

            if currentPathCost < minCost:  # Если текущая стоимость пути < найденной минимальной стоимости
                minCost = currentPathCost  # Обновляем минимальную стоимость
                bestNextCity = city  # Запоминаем следующий город, приводящий к минимальной стоимости
                if self.debug:
                    print(f"{indent}!!!!!!!!!!!!!!!!!!!!НОВЫЙ МИНИМУМ ДЛЯ ГОРОДА {last} НА {depth} УРОВНЕ РЕКУРСИИ!!!!!!!!!!!!!!!!!!!!!!!!!!")
                    print(f"{indent}[ОБНОВЛЕНИЕ] Новый минимум для маски {intToBitMask(mask, self.numCities)} и последнего посещенного города {last}: {minCost}"
                          f"{indent}Чтобы его достичь, нужно из {last} переместиться в следующий город: {bestNextCity}")

        self.costCache[mask][last] = minCost  # Сохраняем минимальную стоимость для текущей маски и последнего города
        self.nextCityMap[mask][last] = bestNextCity  # Сохраняем следующий город для минимальной стоимости

        if self.debug:
            print(f"{indent}[СОХРАНЕНИЕ] costCache[{intToBitMask(mask, self.numCities)}][{last}] = {minCost}")

        return minCost

    
    def solve(self):
        start = self.start
        if self.debug:
            print(f"\n[СТАРТ] Запуск алгоритма коммивояжёра от города {start}\n")
        cost = self.tsp(1 << start, start, depth=0)  # Запускаем рекурсивную tsp, помечая стартовый город посещенным

        if cost >= inf:  # Если стоимость пути >= inf, значит пути нет
            return None
        else:  # Иначе возвращаем минимальную стоимость и полный путь
            return cost, self.restorePath(start)

        
    def restorePath(self, start):
        path = [start]  # Инициализируем путь начальным городом
        mask = 1 << start  # Помечаем начальный город как посещённый в маске
        current = start

        if self.debug:
            print("\n[ВОССТАНОВЛЕНИЕ] Восстановление пути:")
            print(f"Начинаем с города {start} и маски {mask}")

        while True:
            next = self.nextCityMap[mask][current]  # Получаем следующий город из таблицы оптимальных переходов
            if next == -1:  # Если следующий город не найден, путь построен полностью
                break
            if self.debug:
                print(f"Восстанавливаем лучший следующий город по значению в таблице nextCityMap[{intToBitMask(mask, self.numCities)}][{current}] = {next}")
                print(f"Добавляем в цепочку путь {current} -> {next}")
                print(f"Отмечаем в текущей маске посещенный город как отмеченный: {intToBitMask(mask | (1 << next), self.numCities)}. ")
            path.append(next)
            mask |= 1 << next  # Отмечаем следующий город как посещённый
            current = next   # Переходим к следующему городу

        if self.debug:
            print(f"Возвращаемся в город {start}")
        path.append(start)  # Добавляем возвращение в начальный город для замыкания пути
        return path
    
    
# Преобразует целочисленное значение маски в двоичную строку с заданным количеством бит
def intToBitMask(mask, numCities):
    return bin(mask)[2:].zfill(numCities)

def calculateLowerBound(chunks, costMatrix, debug):
    total = 0  # Начальное значение оценки нижней границы

    if debug:
        print("\n  >>> Оценка нижней границы:")
        print(f"      Текущие куски: {chunks}")

    for i, chunk1 in enumerate(chunks):  # Проходим по каждому куску пути
        start1, end1 = chunk1[0], chunk1[-1]  # Начальная и конечная вершины текущего куска
        inMinArc = inf  # Минимальная входящая дуга
        outMinArc = inf  # Минимальная исходящая дуга

        for j, chunk2 in enumerate(chunks):  # Сравниваем с другими кусками
            if i == j:
                continue  # Пропускаем сравнение куска с самим собой
            start2, end2 = chunk2[0], chunk2[-1]

            outArc = costMatrix[end1][start2]  # Стоимость дуги между концом chunk1 и началом chunk2
            inArc = costMatrix[end2][start1]  # Стоимость дуги между концом chunk2 и началом chunk1

            if outArc < outMinArc:
                outMinArc = outArc  # Обновляем минимальную исходящую дугу
            if inArc < inMinArc:
                inMinArc = inArc  # Обновляем минимальную входящую дугу

            if debug:
                print(f"      Рассматриваем дуги: {end1}->{start2} = {outArc}, "
                      f"{end2}->{start1} = {inArc}")

        if inMinArc < inf and outMinArc < inf:
            chunkContribution = inMinArc + outMinArc  # Суммируем легчайшую входящую и исходящую дуги
            total += chunkContribution  # Добавляем в общую нижнюю границу
            if debug:
                print(f"      Добавляем вклад куска {chunk1}: {chunkContribution} (всего: {total})")

    if total:
        result = total / 2  # Делим на 2, т.к. нижняя оценка - полусумма найденных ребер
    else:
        result = 0 if len(chunks) == 1 else inf  # Если путь не построен, то оценка бесконечна

    if debug:
        print(f"    => Итоговая нижняя граница: {result}\n")
    return result


def bestNeighborAlgorithm(costMatrix, debug):
    numCities = len(costMatrix)  # Количество вершин (городов)
    visited = [False] * numCities  # Список посещённых городов
    path = [0]  # Начинаем путь с вершины 0
    visited[0] = True  # Отмечаем вершину 0 как посещённую
    chunks = [[0]] + [[i] for i in range(1, numCities)]  # Начальные куски: один стартовый и остальные одиночные

    totalCost = 0  # Начальная стоимость пути

    while len(path) < numCities:  # Пока не посещены все города
        minCost = inf  # Лучшее (минимальное) значение функции оценки
        bestNextCity = None  # Лучшая следующая вершина
        bestChunks = None  # Лучшая конфигурация кусочков пути

        if debug:
            print(f"\n### ИТЕРАЦИЯ {len(path)} ###")
            print(f"Текущий путь: {path}")
            print(f"Текущие куски: {chunks}")

        for i in range(numCities):  # Перебираем все вершины
            if visited[i]:
                continue  # Пропускаем уже посещённые

            trasitionCost = costMatrix[path[-1]][i]  # Стоимость перехода от последней вершины до i

            # создаём новые chunks с добавленным i
            new_chunks = []
            for chunk in chunks:
                if chunk == path:
                    new_chunks.append(chunk + [i])  # Добавляем i в текущий путь
                elif chunk == [i]:
                    continue  # Удаляем отдельный chunk с i
                else:
                    new_chunks.append(chunk)  # Остальные куски без изменений

            lowerBound = calculateLowerBound(new_chunks, costMatrix, debug)  # Оцениваем нижнюю границу

            score = trasitionCost + lowerBound  # Общая оценка: стоимость перехода + оценка оставшегося пути

            if debug:
                print(f"Пробуем вершину {i}: дуга {path[-1]}->{i} = {trasitionCost}, нижняя граница = {lowerBound}, итог = {score}")
                if score == inf:
                    print("Движение стоп.")


            if score < minCost:  # Обновляем лучший результат
                minCost = score
                bestNextCity = i
                bestChunks = new_chunks

        if bestNextCity is None:  # Если некуда двигаться, прекращаем
            break

        path.append(bestNextCity)  # Добавляем следующую вершину в путь
        visited[bestNextCity] = True  # Отмечаем ее как посещённую
        totalCost += costMatrix[path[-2]][bestNextCity]  # Прибавляем стоимость перехода к общей стоимости
        chunks = bestChunks  # Обновляем лучшую концигурацию кусков пути

        if debug:
            print(f"=> Выбрана вершина {bestNextCity}, стоимость дуги: {costMatrix[path[-2]][bestNextCity]}")
            print(f"   Новый путь: {path}")
            print(f"   Новый общий cost: {totalCost}")

    # Завершаем цикл: возвращаемся в начальную вершину
    totalCost += costMatrix[path[-1]][path[0]]
    path.append(path[0])  # Добавляем в путь начальную вершину для замыкания цикла

    if debug:
        print(f"\nЗавершаем цикл: добавляем дугу {path[-2]}->{path[-1]} = {costMatrix[path[-2]][path[-1]]}")
        print(f"Итоговая стоимость пути: {totalCost}")
        print(f"Финальный путь: {path}")

    return totalCost, path  # Возвращаем общую стоимость и путь


# Считывает матрицу из ввода пользователя
def readInput(numCities):
    matrix = []
    for _ in range(numCities):
        row = list(map(int, input().split()))
        # Заменяет 0 и -1 на inf для представления отсутствия пути
        matrix.append([inf if x in (0, -1) else x for x in row])
    return matrix


# Проверяет корректность матрицы: она должна быть квадратной и не пустой
def checkMatrix(matrix):
    numCities = len(matrix)
    if numCities < 1 or any(len(row) != numCities for row in matrix):
        raise ValueError("Неверная матрица")


if __name__ == "__main__":
    try:
        algorithm_type = int(input('Точный метод/Приближенный алгоритм: АЛШ-1? (1/2): '))
        
        numCities = int(input())
        costMatrix = readInput(numCities)
        checkMatrix(costMatrix)
        
        startInput = input("Введите номер стартового города (или оставьте пустым, чтобы начать с города 0): ").strip()
        start = int(startInput) if startInput else 0  # Если стартовой город не задан, начинаем с 0
        debug = bool(input("Показать отладочный вывод? (1/0): ") == '1')
        
        if(algorithm_type == 1):
            solver = TSPSolver(costMatrix, start=start, debug=debug)
            result = solver.solve()
            if result:
                print(result[0])
                print(' '.join(map(str, result[1])))    
            else:
                print("no path")
                
        elif(algorithm_type == 2):
            cost, result = bestNeighborAlgorithm(costMatrix, debug)
            
            if cost < inf:
                print("\n[РЕЗУЛЬТАТ] Минимальная стоимость:", cost)
                print("[РЕЗУЛЬТАТ] Путь:", " ".join(str(x) for x in result))
            else:
                print("no path")
    except Exception as e:
        print("Ошибка:", e)