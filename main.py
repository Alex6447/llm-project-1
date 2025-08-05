#!/usr/bin/env python3
"""
LLM-ассистент для Telegram
Точка входа в приложение
"""

import asyncio
import os
from dotenv import load_dotenv
from loguru import logger
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

# Импортируем обработчики
from src.bot.handlers import router

# Загружаем переменные окружения
load_dotenv(".env")

# Настраиваем логирование
logger.add(
    os.getenv("LOG_FILE", "bot.log"),
    level=os.getenv("LOG_LEVEL", "INFO"),
    rotation="1 day",
    retention="7 days"
)   

async def main():
    """Основная функция приложения"""
    logger.info("Запуск LLM-ассистента")
    
    # Получаем токен бота
    bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not bot_token:
        logger.error("TELEGRAM_BOT_TOKEN не найден в переменных окружения")
        return
    
    # Тестируем подключение к LLM
    try:
        from src.llm.client import LLMClient
        llm_client = LLMClient()
        llm_connected = await llm_client.test_connection()
        if not llm_connected:
            logger.warning("⚠️ LLM не подключен, но бот будет работать с заглушками")
    except Exception as e:
        logger.warning(f"⚠️ Ошибка инициализации LLM: {e}")
    
    # Инициализируем бота и диспетчер
    bot = Bot(token=bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    
    # Регистрируем роутер с обработчиками
    dp.include_router(router)
    
    logger.info("Бот инициализирован, запускаем...")
    
    try:
        # Запускаем бота
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Ошибка при запуске бота: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Приложение остановлено пользователем")
    except Exception as e:
        logger.error(f"Ошибка запуска приложения: {e}") 