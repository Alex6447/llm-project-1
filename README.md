# LLM-ассистент для Telegram

Интеллектуальный Telegram-бот с интеграцией LLM через OpenRouter API для консультаций и поддержки клиентов.

## 🚀 Быстрый старт

### Предварительные требования

- Python 3.8+
- Docker (опционально)
- Telegram Bot Token (получить у @BotFather)
- OpenRouter API Key (получить на https://openrouter.ai/)

### Установка и запуск

1. **Клонируйте репозиторий:**
   ```bash
   git clone <repository-url>
   cd llm-project-1
   ```

2. **Настройте переменные окружения:**
   ```bash
   cp .env.example .env
   # Отредактируйте .env файл, добавив ваши токены
   ```

3. **Установите зависимости:**
   ```bash
   make install
   # или
   pip install -e .
   ```

4. **Запустите приложение:**
   ```bash
   make run
   # или
   python main.py
   ```

### Запуск в Docker

```bash
# Собрать образ
make docker-build

# Запустить контейнер
make docker-run
```

## 📁 Структура проекта

```
llm-project-1/
├── bot/              # Обработчики Telegram бота
├── llm/              # Клиент для работы с LLM
├── tests/            # Тесты
├── doc/              # Документация
├── main.py           # Точка входа
├── pyproject.toml    # Конфигурация проекта
├── Dockerfile        # Docker конфигурация
├── Makefile          # Автоматизация
└── .env              # Переменные окружения
```

## 🔧 Конфигурация

Основные переменные окружения в `.env`:

- `TELEGRAM_BOT_TOKEN` - токен Telegram бота
- `OPENROUTER_API_KEY` - API ключ OpenRouter
- `LLM_MODEL` - модель LLM (например: openai/gpt-3.5-turbo)
- `LLM_TEMPERATURE` - температура модели (0.0-1.0)
- `LOG_LEVEL` - уровень логирования

## 🧪 Тестирование

```bash
make test
```

## 📝 Логи

Логи сохраняются в файл `bot.log`:

```bash
make logs
```

## 🤝 Разработка

Следуйте принципам из документации:
- [@vision.md](doc/vision.md) - техническое видение
- [@conventions.md](doc/conventions.md) - стандарты кода
- [@tasklist.md](doc/tasklist.md) - план разработки

## 📄 Лицензия

MIT License