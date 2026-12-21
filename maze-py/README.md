# Maze-Py

Генератор лабиринтов и фреймворк для алгоритмов поиска пути: сетка клеток, взвешенные проходы, генераторы, решатели и визуализация.

## Два этапа

1. **Базовый лабиринт** - `--traps 0`. Реализуйте DFS и Дейкстру и сравните все три алгоритма на обычной карте (можно с петлями `--braid 0.25`).
2. **Лабиринт с ловушками** - `--traps 0.15 --trap-cost 5`. Та же карта, но часть клеток дорогая: BFS ищет минимум шагов, DFS - любой путь, Дейкстра - минимум стоимости.

```bash
# этап 1
python main.py --traps 0 --braid 0.25 --solver all --seed 42

# этап 2
python main.py --traps 0.15 --trap-cost 5 --braid 0.25 --solver all --seed 42
```

## Установка и запуск

```bash
# Linux / macOS / WSL
python3 -m venv .venv
source .venv/bin/activate

# Windows PowerShell
python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -e .          # необязательно: зависимостей нет

# BFS на взвешенном лабиринте
python main.py --width 20 --height 10 --generator random-growth --solver bfs --seed 42
```

Без установки, из корня репозитория, тоже работает: `python main.py ...` (пакет лежит в `src/`). `uv` не обязателен.

## Веса рёбер

Вес - стоимость прохода между двумя соседними клетками:

```python
for neighbor, weight in cell.links.items():
    ...  # weight: float, всегда > 0
```

`random-growth` выдаёт веса из `(0.5, 1.0, 2.0, 3.0)`; у `spanning-tree`, `binary-tree` и `sidewinder` все проходы весят `1.0`. Кроме веса прохода есть стоимость входа в клетку - `Cell.cost` (по умолчанию `1.0`). Стоимость хода:

```python
cost = grid.move_cost(cell, neighbor)  # cell.links[neighbor] * neighbor.cost
```

BFS и DFS не используют веса и стоимость при поиске (BFS - минимум шагов, DFS - любой путь), но `path_cost` в отчёте считает реальную стоимость маршрута. Дейкстра должна использовать `move_cost`.

Без петель лабиринт - дерево, и путь между клетками единственный: Дейкстра и BFS найдут один и тот же маршрут (различаются `cost`, `visited` и `time`). С `--braid` появляются циклы, и маршруты могут разойтись: BFS минимизирует шаги, Дейкстра - стоимость.

## Петли (braiding)

`--braid P` открывает у каждого тупика с вероятностью `P` дополнительный проход к случайному соседу без стены. Появляются циклы; новые проходы весят `1.0`.

```bash
python main.py --generator random-growth --braid 0.25 --solver bfs --seed 42
make bfs BRAID=0.25
```

`P=0` - обычное дерево, `P=1` - убрать все тупики, где это возможно. С петлями маршруты BFS и Дейкстры могут отличаться: например, на `random-growth` 12x10 с `--braid 0.6` и `--seed 2` BFS может дать 20 шагов стоимостью 32, а Дейкстра - 22 шага стоимостью 25.

## Ловушки и лабиринт

`--traps P` с вероятностью `P` делает клетку ловушкой: вход в неё стоит в `--trap-cost` раз дороже (по умолчанию 5). Старт и цель ловушками не бывают; ловушки проходимы, поэтому путь есть всегда, но Дейкстра старается их обойти.

Ловушки можно сочетать с полным braiding: `--braid 1 --traps 0.5` убирает все тупики, но оставляет ловушки и циклы.

```bash
python main.py --width 12 --height 8 --generator random-growth \
  --braid 0.5 --traps 0.2 --trap-cost 5 --solver all --show-paths --seed 2
```

На такой карте три алгоритма дают три разных ответа:

```text
algorithm  found  steps   cost  visited    time
BFS        Y       18  51.50       92    0.04ms
DFS        Y       18  48.50       85    0.04ms
DIJKSTRA   Y       20  37.00       91    0.11ms
```

BFS нашёл самый короткий по шагам путь, но он идёт через ловушки и стоит 51.5; Дейкстра прошла на 2 шага длиннее, зато стоила 37. DFS нашла свой путь - не самый короткий и не самый дешёвый. `--show-paths` печатает все три маршрута.

`--solver all` запускает всё, что реализовано; заготовки DFS/Дейкстры показываются как "не реализован". `--export-json` работает только с одним солвером (у анимации один маршрут). В ASCII ловушки отмечены `!`, в просмотрщике - тёмные клетки с белой точкой.

## Что реализовать: алгоритм Дейкстры

Откройте `src/maze_py/solvers/dijkstra.py` и реализуйте `_traverse`. Всё остальное уже подключено: класс экспортируется, CLI знает `--solver dijkstra`, `make dij` запускает его, а `MazeSolver.solve` сам посчитает `path_cost` и заполнит статистику.

Внутри `_traverse` доступно:

- `tree.root` - старт, `tree.grid.cell(*target)` - цель;
- `tree.grid.move_cost(cell, neighbor)` - стоимость хода с учётом ловушки;
- `cell.links` - сосед -> вес прохода;
- `self._build_path(parents, target)` - восстановление пути по словарю "клетка -> родитель";
- `recorder.record("solve", "explore", cell=..., parent=..., distance=cost)` - шаг для визуализации: у Дейкстры `distance` - стоимость достижения клетки (у BFS - глубина в шагах).

Проверка:

```bash
python main.py --width 20 --height 10 --generator random-growth \
  --braid 0.4 --traps 0.2 --trap-cost 5 --solver dijkstra --seed 42
make dij          # то же через Makefile
```

Пока алгоритм не реализован, команда печатает сообщение-заглушку и выходит.

## DFS

Заготовка уже лежит в `src/maze_py/solvers/depth_first.py`: реализуйте `_traverse`.

```bash
python main.py --width 20 --height 10 --generator random-growth \
  --braid 0.4 --solver dfs --seed 42
make dfs
```

DFS не гарантирует кратчайший путь и не учитывает ловушки - именно это и интересно сравнить с BFS и Дейкстрой на лабиринте.

## Параметры командной строки

| Параметр | Назначение |
| - | - |
| `--width N`, `--height N` | размер лабиринта в клетках |
| `--start X Y` | старт (по умолчанию `0 0`) |
| `--target X Y` | цель (по умолчанию правый нижний угол) |
| `--seed N` | зерно: лабиринт, веса, петли и ловушки воспроизводимы |
| `--braid P` | доля тупиков, у которых открыть петлю (`0..1`; `0` - без петель) |
| `--traps P` | доля клеток-ловушек (`0..1`; `0` - обычный лабиринт) |
| `--trap-cost C` | во сколько раз дороже вход в ловушку (`C > 1`, по умолчанию 5) |
| `--generator NAME` | `spanning-tree`, `binary-tree`, `random-growth`, `sidewinder` |
| `--solver NAME` | `bfs`, `dfs`, `dijkstra`, `all` |
| `--show-paths` | печатать полные маршруты (удобно с `--solver all`) |
| `--export-json PATH` | сохранить анимацию для просмотрщика (один солвер) |

## Makefile

```bash
make help                  # все цели и текущие значения переменных
make build                 # синтаксис и импорты (compileall), без uv
make run                   # 25x15, BFS, экспорт в web/data/latest.json
make run SOLVER=dijkstra TRAPS=0.2
make run SOLVER=all        # таблица, без экспорта JSON
make bfs                   # то же, что make run SOLVER=bfs
make dfs                   # DFS (заготовка)
make dij                   # Дейкстра (заготовка)
make compare               # все три алгоритма, таблица
make traps                 # run с TRAPS=0.5: много ловушек
make server                # просмотрщик на http://localhost:8000 (каталог web/)

make bfs BRAID=0                 # дерево без петель
make bfs BRAID=1                 # убрать тупики, где возможно
make compare TRAPS=0.2 TRAP_COST=5    # лабиринт с ловушками
make traps SOLVER=dijkstra    # TRAPS=0.5 для контраста BFS и Дейкстры
make server PORT=8001            # другой порт
```

По умолчанию `make run` строит небольшую карту 25x15: `random-growth`, `BRAID=0.25`, `TRAPS=0.15`, старт `(2,2)`, BFS. Петель и ловушек достаточно, чтобы BFS шёл заметно длиннее и нагляднее, чем по пустому дереву; для ещё более контрастного примера - `make traps` (`TRAPS=0.5`).

Переменные: `WIDTH`, `HEIGHT`, `START_X`, `START_Y`, `GENERATOR` (`spanning-tree`, `binary-tree`, `random-growth`, `sidewinder`), `SOLVER`, `BRAID`, `TRAPS`, `TRAP_COST`, `PORT`. `START_X/START_Y` должны быть внутри лабиринта: для маленькой карты задайте, например, `START_X=0 START_Y=0`. `make run` и `make bfs/dfs/dij` сохраняют повтор в `web/data/latest.json`; `SOLVER=all` и `make compare` только печатают таблицу, потому что у анимации один маршрут.

## Визуализация

```bash
python main.py --width 40 --height 20 --generator random-growth --braid 0.3 \
  --traps 0.2 --trap-cost 5 --solver bfs --seed 123 \
  --export-json web/data/latest.json
cd web
python -m http.server 8000
# http://localhost:8000
```

В JSON попадают события генерации и решения. У события `link` есть `weight` - вес прохода; у `trap` - клетка и её стоимость; петли из braiding тоже пишутся событиями `link`. Просмотрщик в серой гамме: стены и фон чёрные, проходы белые, исследованные клетки - оттенки серого от светло-серого (0) до тёмно-серого (максимум). Глубина нормируется по максимуму, он показан в легенде. Финальный путь - красная линия, ловушки - тёмные клетки с точкой. У `solve/explore` есть `distance`: у BFS - глубина в шагах, у Дейкстры - накопленная стоимость; просмотрщик красит исследование по этому значению. `--solver all` не экспортирует JSON: у анимации один маршрут.

## Тесты

```bash
python -m pytest               # если pytest установлен
uv run --with pytest pytest    # или через uv
```

## Структура

```text
src/maze_py/
|-- grid.py            # Cell, MazeGrid, MazeTree, braid, traps
|-- animation.py       # AnimationRecorder
|-- exporters.py       # запись JSON для просмотрщика
|-- generators/        # spanning_tree, binary_tree, random_growth, sidewinder
|-- renderers/         # ASCII (ловушки - `!`)
`-- solvers/
    |-- base.py        # MazeSolver: solve, _build_path, _path_cost
    |-- breadth_first.py
    |-- depth_first.py # заготовка DFS
    |-- dijkstra.py    # заготовка Дейкстры
    `-- results.py     # SolverStats, MazeSolution
main.py                # CLI
web/                   # canvas-просмотрщик
tests/                 # генераторы, braiding, ловушки, BFS-анимация
```
