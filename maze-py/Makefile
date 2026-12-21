# Maze-Py: генерация, решение и просмотр лабиринтов.

# Python: предпочитаем .venv, если он есть; иначе - системный.
VENV_PYTHON := $(firstword $(wildcard .venv/Scripts/python.exe .venv/bin/python))
ifeq ($(VENV_PYTHON),)
ifeq ($(OS),Windows_NT)
PYTHON ?= python
else
PYTHON ?= python3
endif
else
PYTHON ?= $(VENV_PYTHON)
endif

# Конфигурация лабиринта
# Стандартный пример: небольшая карта, но с петлями и ловушками -
# BFS проходит заметно длиннее и нагляднее, чем на пустом дереве.
WIDTH := 25
HEIGHT := 15
START_X := 2
START_Y := 2
GENERATOR := random-growth
# GENERATOR := binary-tree
# GENERATOR := spanning-tree
# GENERATOR := sidewinder
# Доля тупиков, у которых открыть петлю (0 - дерево без циклов).
BRAID := 0.25
# Доля клеток-ловушек и во сколько раз дороже вход в них.
TRAPS := 0.15
TRAP_COST := 5
EXPORT_FILE := web/data/latest.json

# Солвер по умолчанию для `make run`: bfs, dfs, dijkstra или all.
SOLVER ?= bfs
PORT ?= 8000

ifeq ($(SOLVER),all)
RUN_EXPORT :=
else
RUN_EXPORT := --export-json $(EXPORT_FILE)
endif

.PHONY: help build run bfs dfs dij compare traps server

.DEFAULT_GOAL := help

help:
	@echo "Maze-Py"
	@echo ""
	@echo "  make build                 подготовить окружение и проверить импорты"
	@echo "  make run [SOLVER=...]      запустить солвер и сохранить повтор"
	@echo "  make compare               BFS/DFS/Дейкстра на одной карте"
	@echo "  make traps                 run с TRAPS=0.5 (много ловушек)"
	@echo "  make bfs | dfs | dij       готовые запуски"
	@echo "  make server                просмотрщик на http://localhost:$(PORT)"
	@echo ""
	@echo "Переменные:"
	@echo "  WIDTH=$(WIDTH) HEIGHT=$(HEIGHT) START=$(START_X),$(START_Y)"
	@echo "  GENERATOR=$(GENERATOR)  BRAID=$(BRAID)  TRAPS=$(TRAPS)  TRAP_COST=$(TRAP_COST)"
	@echo "  SOLVER=$(SOLVER)  PORT=$(PORT)"
	@echo ""
	@echo "Примеры:"
	@echo "  make run SOLVER=dijkstra TRAPS=0.2"
	@echo "  make traps SOLVER=dijkstra     TRAPS=0.5 для контраста BFS и Дейкстры"
	@echo "  make compare WIDTH=20 HEIGHT=12 BRAID=0.5 TRAPS=0.2"
	@echo "  make run   (затем)   make server"
	@echo ""
	@echo "Python: $(PYTHON)"
	@echo "uv не требуется: цели работают на обычном python/python3."

build:
	"$(PYTHON)" -m compileall -q src main.py
	"$(PYTHON)" -c "import src.maze_py"

run:
	"$(PYTHON)" main.py \
		--start $(START_X) $(START_Y) \
		--width $(WIDTH) --height $(HEIGHT) \
		$(RUN_EXPORT) \
		--generator $(GENERATOR) \
		--braid $(BRAID) \
		--traps $(TRAPS) \
		--trap-cost $(TRAP_COST) \
		--solver $(SOLVER)

bfs:
	$(MAKE) run SOLVER=bfs

dfs:
	$(MAKE) run SOLVER=dfs

dij:
	$(MAKE) run SOLVER=dijkstra

compare:
	$(MAKE) run SOLVER=all

traps:
	$(MAKE) run TRAPS=0.5

server:
	"$(PYTHON)" -m http.server $(PORT) --directory web
