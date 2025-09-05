#include <iostream>
#include <vector>
#include <stack>
#include <iomanip>
#include <cassert>

// Структура, представляющая квадратный обрезок доски
struct Square {
    int x = 0;  // Координата X левого верхнего угла квадрата
    int y = 0;  // Координата Y левого верхнего угла квадрата
    int side = 0;  // Длина стороны квадрата
    Square(int x, int y, int side) : x(x), y(y), side(side) {}
};

// Класс для решения задачи
class Table {
private:
    std::vector<std::vector<int>> grid;  // Сетка для хранения состояния доски (заполнена ли клетка)
    std::vector<std::vector<int>> bestGrid;  // Лучшее расположение квадратов
    std::stack<Square> bestPlacement;  // Стек для хранения расположений квадратов в лучшем решении

    int minSquares = 0;  // Минимальное количество обрезков для покрытия столешницы

    int tempY = 0;  // Временная переменная для координаты Y
    int tempX = 0;  // Временная переменная для координаты X
    int width;  // Размер столешницы
    int squaresCounter = 0;  // Счётчик обрезков

    int currentSquare;  // Текущий размер квадрата для размещения

    std::stack<Square> squares;  // Стек для хранения текущего состояния квадратов

    // Функция проверки возможности удалить квадрат
    bool canRemoveSquare(int x, int y, int side) {
        if (x < 0 || x + side > width) return false;  // Проверка на выход за пределы по X
        if (y < 0 || y + side > width) return false;  // Проверка на выход за пределы по Y
        if (squares.empty()) return false;  // Если стек пустой, нельзя удалить квадрат
        return true;
    };

    // Функция, которая выполняет решение с расставленными квадратами
    void computeArrangement() {
        initializeArrangement();  // Инициализация начального расположения квадратов
        int min = width * width;  // Начальная минимальная площадь (наибольшая возможная)
        minSquares = min;  // Устанавливаем минимальное количество квадратов
        do {
            if (fillAlignment()) {  // Пробуем расставить квадраты
                if (squaresCounter < min) {  // Если количество квадратов меньше, чем текущее минимальное
                    bestPlacement = squares;  // Обновляем лучшее расположение
                    bestGrid = grid;  // Обновляем сетку с лучшим расположением
                    min = squaresCounter;  // Обновляем минимальное количество квадратов
                    minSquares = min;  // Обновляем минимальное количество квадратов
                    std::cout << "Updated Best Grid (Step " << squaresCounter << "):" << std::endl;
                    printGrid(bestGrid);  // Выводим обновленную сетку
                }
            }
            if (!backtrack())  // Если не можем продолжать, выходим
                break;
        } while (true);
        result = minSquares;
    }

    // Функция для вывода результата
    void outputArrangement(int pow = 1) {
        std::cout << "Quantity: " << minSquares << std::endl;  // Выводим минимальное количество квадратов
        for (int i = 0; i < minSquares; i++) {  // Проходим по всем квадратам
            Square temp = bestPlacement.top();  // Получаем верхний элемент стека
            bestPlacement.pop();  // Убираем этот элемент из стека
            std::cout << "x: " <<temp.x * pow + 1
            	<< " y: " << temp.y * pow + 1
            	<< " side: "<< temp.side * pow
            	<< std::endl;  // Выводим координаты и сторону квадрата
        }
    }

    // Функция для печати текущего состояния доски
    void printGrid(const std::vector<std::vector<int>>& grid) {
        for (int i = 0; i < width; i++) {
            for (int j = 0; j < width; j++) {
                std::cout << std::setw(2) << grid[i][j] << " ";  // Выводим состояние клетки
            }
            std::cout << std::endl;  // Переводим строку
        }
        std::cout << std::endl;
    }

    // Инициализация расположения квадратов на сетке
    void initializeArrangement() {
        for (int i = 0; i < width; i++) {
            for (int j = 0; j < width; j++) {
                if (i < width/2 + 1 && j < width/2 + 1) {
                    grid[i][j] = 1;  // Первая часть доски заполняется первым типом квадрата
                }
                else if (j < width/2) {
                    grid[i][j] = 2;  // Вторая часть доски заполняется вторым типом квадрата
                }
                else if (i < width/2) {
                    grid[i][j] = 3;  // Третья часть доски заполняется третьим типом квадрата
                }
            }
        }

        squaresCounter = 3;  // Начальный счётчик квадратов
        squares.push(Square(0, 0, width/2 + 1));  // Добавляем квадрат в стек
        squares.push(Square(width/2 + 1, 0, width/2));  // Добавляем второй квадрат
        squares.push(Square(0, width/2 + 1, width/2));  // Добавляем третий квадрат
        tempX = width / 2;
        tempY = width / 2;
    }

    // Функция для заполнения доски
    bool fillAlignment() {
        if (currentSquare == 0)
            currentSquare = width / 2;  // Начинаем с половины ширины доски
        for (int i = width/2; i < width; i++) {
            for (int j = width/2; j < width; j++) {
                if (grid[i][j] == 0) {  // Если клетка пустая
                    tempY = i;
                    tempX = j;
                    if (squaresCounter >= minSquares) {  // Если количество квадратов превышает минимальное, выходим
                        return false;
                    }
                    while (true) {
                        if (placeSquare()) {  // Пробуем разместить квадрат
                            currentSquare = width / 2;  // Сброс размера квадрата
                            break;
                        }
                        else {
                            currentSquare--;  // Если не удалось разместить квадрат, уменьшаем его размер
                        }
                    }
                }
            }
        }
        return true;
    }

    // Функция для размещения квадрата
    bool placeSquare() {
        if (tempX + currentSquare > width || tempY + currentSquare > width) return false;  // Если квадрат выходит за пределы, не размещаем
        for (int i = tempY; i < tempY + currentSquare; i++) {
            for (int j = tempX; j < tempX + currentSquare; j++) {
                if (grid[i][j])  // Если клетка уже занята, не можем разместить квадрат
                    return false;
            }
        }
        squaresCounter++;  // Увеличиваем счётчик квадратов
        for (int i = tempY; i < tempY + currentSquare; i++) {  // Заполняем клетки сетки
            for (int j = tempX; j < tempX + currentSquare; j++) {
                grid[i][j] = squaresCounter;  // Отмечаем клетки как занятые
            }
        }
        squares.push(Square(tempX, tempY, currentSquare));  // Добавляем квадрат в стек
        return true;
    }

    // Функция для удаления квадрата
    void removeSquare(int x, int y, int side) {
        if (!canRemoveSquare(x, y, side))  // Проверка возможности удаления
            return;
        for (int i = y; i < y + side; i++) {  // Очищаем клетки, занятые квадратом
            for (int j = x; j < x + side; j++) {
                grid[i][j] = 0;
            }
        }
        squares.pop();  // Убираем квадрат из стека
        squaresCounter--;  // Уменьшаем счётчик квадратов
    }

    // Функция для выполнения отката (backtracking)
    bool backtrack() {
        Square temp = squares.top();  // Берём последний добавленный квадрат
        while (squares.size() > 3 && temp.side == 1) {  // Если размер квадрата равен 1, удаляем его
            removeSquare(squares.top().x, squares.top().y, squares.top().side);
            temp = squares.top();
        }

        if (squares.size() == 3) {  // Если стек содержит только 3 квадрата, возвращаем false
            return false;
        }
        removeSquare(squares.top().x, squares.top().y, squares.top().side);  // Удаляем квадрат из стека
        currentSquare = temp.side - 1;  // Уменьшаем размер квадрата для следующей попытки
        return true;
    }

public:
    int result;
    // Основная функция для решения задачи
    void solve() {
        if (width % 2 == 0) {  // Если размер чётный, размещаем 4 квадрата
            result = 4;
            std::cout << "Quantity: " <<  minSquares << std::endl;
            std::cout << "x: " << 1 << " y: " << 1 << " side: " << width / 2 << '\n';
            std::cout << "x: " << width / 2 + 1
                    << " y: " << 1
                    << " side: " << width / 2
                    << '\n';
            std::cout << "x: " << 1
                    << " y: " << width / 2 + 1
                    << " side: " << width / 2
                    << '\n';
            std::cout << "x: " << width / 2 + 1
                    << " y: " << width / 2 + 1
                    << " side: " << width / 2
                    << '\n';
                return;
        }

        if (width % 3 == 0) {  // Если размер кратен 3
            int tempW = width;
            width = 3;
            computeArrangement();
            outputArrangement(tempW / width);
            return;
        }

        if (width % 5 == 0) {  // Если размер кратен 5
            int tempW = width;
            width = 5;
            computeArrangement();
            outputArrangement(tempW / width);
            return;
        }

        computeArrangement();  // Стандартное вычисление расположения
        outputArrangement();  // Выводим результат
    }

    // Конструктор класса, принимающий размер столешницы
    Table(int width) {
        this->width = width;  // Устанавливаем размер столешницы
        grid.resize(width);  // Резервируем память под сетку
        for (int i = 0; i < width; i++) {
            grid[i].resize(width);  // Резервируем память для каждой строки
            for (int j = 0; j < width; j++) {
                grid[i][j] = 0;  // Инициализируем сетку нулями (все клетки пустые)
            }
        }
    }
};

void test(int side, int expected_min_squares) {
    Table solution(side);
    solution.solve();
    assert(solution.result == expected_min_squares && "Test failed!");
    std::cout << "Test passed!" << std::endl;
}


int main() {
    std::cout << "Test the program?(y/n): ";
    std::string choice;
    std::cin >> choice;
    if(choice == "y"){
        test(4, 4); 
        test(9, 6); 
        test(10, 4);
        test(5, 8);
        test(29, 14);
        test(19, 13);
        std::cout << "All tests passed!" << std::endl;
    }
    std::cout << "Input table size: ";
    int side;
    if (std::cin >> side && side >= 2) {  // Ввод размера столешницы
        Table solution(side);  // Создаём объект для решения задачи
        solution.solve();  // Вызываем решение
    } else {
        std::cout << "Wrong input\n";  // Обработка неверного ввода
    }
    return 0;
}
