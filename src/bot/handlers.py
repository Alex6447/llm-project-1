"""
Обработчики сообщений Telegram бота
"""

import os
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart, Command
from loguru import logger

# Импортируем LLM компоненты
from src.llm.client import LLMClient
from src.llm.prompt import get_system_prompt, get_welcome_message

# Импортируем диалоговую систему
from src.bot.dialogs import DialogManager

# Создаем роутер для обработчиков
router = Router()

# Глобальные экземпляры
llm_client = None
dialog_manager = None

@router.message(CommandStart())
async def cmd_start(message: Message):
    """Обработчик команды /start"""
    global dialog_manager
    
    user_id = message.from_user.id
    chat_id = message.chat.id
    
    logger.info(f"Пользователь {user_id} запустил бота")
    
    # Инициализируем менеджер диалогов, если еще не инициализирован
    if dialog_manager is None:
        max_history = int(os.getenv("MAX_HISTORY_MESSAGES", "20"))
        dialog_manager = DialogManager(max_history_messages=max_history)
    
    # Очищаем предыдущий диалог при /start
    dialog_manager.clear_dialog(chat_id, user_id)
    
    # Добавляем системное сообщение
    dialog_manager.add_message(chat_id, user_id, "system", get_system_prompt())
    
    welcome_text = get_welcome_message()
    
    await message.answer(welcome_text)

@router.message(Command("help"))
async def cmd_help(message: Message):
    """Обработчик команды /help"""
    logger.info(f"Пользователь {message.from_user.id} запросил помощь")
    
    help_text = (
        "📚 Доступные команды:\n\n"
        "/start - Начать работу с ботом\n"
        "/help - Показать эту справку\n"
        "/info - Информация о боте\n"
        "/clear - Очистить историю диалога\n\n"
        "💡 Просто напишите мне сообщение, и я отвечу на ваши вопросы!\n"
        "📝 Я помню контекст нашего разговора."
    )
    
    await message.answer(help_text)

@router.message(Command("info"))
async def cmd_info(message: Message):
    """Обработчик команды /info"""
    logger.info(f"Пользователь {message.from_user.id} запросил информацию")
    
    info_text = (
        "ℹ️ Информация о боте:\n\n"
        "🤖 Версия: 0.1.0\n"
        "🧠 Модель: LLM через OpenRouter\n"
        "💬 Функции: Консультации и поддержка\n"
        "📝 История диалогов: Сохраняется контекст\n\n"
        "Разработано с использованием aiogram и OpenAI API"
    )
    
    await message.answer(info_text)

@router.message(Command("clear"))
async def cmd_clear(message: Message):
    """Обработчик команды /clear - очистка диалога"""
    global dialog_manager
    
    user_id = message.from_user.id
    chat_id = message.chat.id
    
    logger.info(f"Пользователь {user_id} очистил диалог")
    
    if dialog_manager:
        dialog_manager.clear_dialog(chat_id, user_id)
        # Добавляем новое системное сообщение
        dialog_manager.add_message(chat_id, user_id, "system", get_system_prompt())
    
    await message.answer("🗑️ История диалога очищена. Начинаем новый разговор!")

@router.message(F.text)
async def handle_text_message(message: Message):
    """Обработчик текстовых сообщений"""
    global llm_client, dialog_manager
    
    user_id = message.from_user.id
    chat_id = message.chat.id
    text = message.text
    
    logger.info(f"Получено сообщение от {user_id}: {text[:50]}...")
    
    try:
        # Инициализируем компоненты, если еще не инициализированы
        if llm_client is None:
            llm_client = LLMClient()
        
        if dialog_manager is None:
            max_history = int(os.getenv("MAX_HISTORY_MESSAGES", "20"))
            dialog_manager = DialogManager(max_history_messages=max_history)
        
        # Добавляем сообщение пользователя в диалог
        dialog_manager.add_message(chat_id, user_id, "user", text)
        
        # Получаем историю диалога для LLM
        messages = dialog_manager.get_messages_for_llm(chat_id, user_id)
        
        # Получаем ответ от LLM
        response_text = await llm_client.generate_response(messages)
        
        # Добавляем ответ ассистента в диалог
        dialog_manager.add_message(chat_id, user_id, "assistant", response_text)
        
        logger.info(f"LLM ответил пользователю {user_id}: {len(response_text)} символов")
        
    except Exception as e:
        logger.error(f"Ошибка при обработке сообщения: {e}")
        response_text = (
            "Извините, произошла ошибка при обработке вашего сообщения. "
            "Попробуйте еще раз или обратитесь к администратору."
        )
    
    await message.answer(response_text)

@router.message()
async def handle_other_messages(message: Message):
    """Обработчик всех остальных типов сообщений"""
    logger.info(f"Получено сообщение неизвестного типа от {message.from_user.id}")
    
    await message.answer(
        "❌ Извините, я пока поддерживаю только текстовые сообщения.\n"
        "Пожалуйста, отправьте текстовое сообщение."
    ) 