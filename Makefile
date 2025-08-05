.PHONY: help dev install clean build run stop logs

# Показать доступные команды
help:
	@echo "Доступные команды:"
	@echo "  help     - Показать это сообщение"
	@echo "  dev      - Запуск в режиме разработки (без Docker)"
	@echo "  install  - Установка зависимостей"
	@echo "  clean    - Очистка кэшей"
	@echo ""
	@echo "Docker команды:"
	@echo "  build    - Сборка Docker образа"
	@echo "  run      - Запуск контейнера"
	@echo "  stop     - Остановка контейнера"
	@echo "  logs     - Просмотр логов"

# Запуск в режиме разработки
dev:
	uv run main.py

# Установка зависимостей
install:
	uv sync

# Очистка кэшей
clean:
	rm -rf .venv
	rm -f app.log

# === Docker команды (согласно @vision.md) ===

# Сборка Docker образа
build:
	docker-compose build

# Запуск контейнера
run:
	docker-compose up -d

# Остановка контейнера
stop:
	docker-compose down

# Просмотр логов
logs:
	docker-compose logs -f