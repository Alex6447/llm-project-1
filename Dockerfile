# Dockerfile для LLM-ассистента Telegram
FROM python:3.11-slim

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Установка uv
RUN pip install uv

# Рабочая директория
WORKDIR /app

# Копируем файл README.md
COPY README.md ./README.md

# Копируем файлы конфигурации
COPY pyproject.toml uv.lock ./

RUN pip install uv
# Устанавливаем зависимости
RUN uv sync --frozen

# Копируем исходный код
COPY src/ ./src/

# Копируем системные промпты
COPY main.py ./main.py
COPY .env ./.env

# Создаем пользователя для безопасности
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app
USER app

# Порт не нужен для Telegram бота (polling)
# EXPOSE не используется

# Команда запуска
CMD ["uv", "run", "main.py"]