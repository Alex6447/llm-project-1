"""
Модель данных для хранения истории диалогов
"""

from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
from loguru import logger

@dataclass
class Message:
    """Структура сообщения"""
    role: str  # "system" | "user" | "assistant"
    content: str  # Содержимое сообщения
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class Dialog:
    """Структура диалога"""
    chat_id: int
    user_id: int
    messages: List[Message] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)

class DialogManager:
    """Менеджер для управления диалогами"""
    
    def __init__(self, max_history_messages: int = 20):
        """
        Инициализация менеджера диалогов
        
        Args:
            max_history_messages: Максимальное количество сообщений в истории
        """
        self.dialogs: Dict[int, Dialog] = {}
        self.max_history_messages = max_history_messages
        logger.info(f"DialogManager инициализирован с лимитом {max_history_messages} сообщений")
    
    def get_dialog(self, chat_id: int, user_id: int) -> Dialog:
        """
        Получает или создает диалог для пользователя
        
        Args:
            chat_id: ID чата
            user_id: ID пользователя
            
        Returns:
            Dialog: Диалог пользователя
        """
        dialog_key = f"{chat_id}_{user_id}"
        
        if dialog_key not in self.dialogs:
            self.dialogs[dialog_key] = Dialog(chat_id=chat_id, user_id=user_id)
            logger.info(f"Создан новый диалог для пользователя {user_id}")
        
        return self.dialogs[dialog_key]
    
    def add_message(self, chat_id: int, user_id: int, role: str, content: str) -> None:
        """
        Добавляет сообщение в диалог
        
        Args:
            chat_id: ID чата
            user_id: ID пользователя
            role: Роль отправителя ("user", "assistant", "system")
            content: Содержимое сообщения
        """
        dialog = self.get_dialog(chat_id, user_id)
        
        # Создаем новое сообщение
        message = Message(role=role, content=content)
        dialog.messages.append(message)
        dialog.updated_at = datetime.now()
        
        # Обрезаем историю, если превышен лимит
        if len(dialog.messages) > self.max_history_messages:
            # Оставляем системное сообщение и последние сообщения
            system_messages = [msg for msg in dialog.messages if msg.role == "system"]
            other_messages = [msg for msg in dialog.messages if msg.role != "system"]
            
            # Оставляем последние сообщения (с учетом системных)
            keep_count = self.max_history_messages - len(system_messages)
            if keep_count > 0:
                dialog.messages = system_messages + other_messages[-keep_count:]
            else:
                dialog.messages = system_messages
        
        logger.info(f"Добавлено сообщение в диалог {user_id}: {role} ({len(content)} символов)")
    
    def get_messages_for_llm(self, chat_id: int, user_id: int) -> List[Dict[str, str]]:
        """
        Получает сообщения в формате для LLM
        
        Args:
            chat_id: ID чата
            user_id: ID пользователя
            
        Returns:
            List[Dict[str, str]]: Список сообщений для LLM
        """
        dialog = self.get_dialog(chat_id, user_id)
        
        # Конвертируем в формат для LLM
        messages = []
        for msg in dialog.messages:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        logger.info(f"Подготовлено {len(messages)} сообщений для LLM (пользователь {user_id})")
        return messages
    
    def clear_dialog(self, chat_id: int, user_id: int) -> None:
        """
        Очищает диалог пользователя
        
        Args:
            chat_id: ID чата
            user_id: ID пользователя
        """
        dialog_key = f"{chat_id}_{user_id}"
        if dialog_key in self.dialogs:
            del self.dialogs[dialog_key]
            logger.info(f"Диалог пользователя {user_id} очищен")
    
    def get_dialog_stats(self) -> Dict[str, int]:
        """
        Получает статистику диалогов
        
        Returns:
            Dict[str, int]: Статистика
        """
        total_dialogs = len(self.dialogs)
        total_messages = sum(len(dialog.messages) for dialog in self.dialogs.values())
        
        return {
            "total_dialogs": total_dialogs,
            "total_messages": total_messages,
            "avg_messages_per_dialog": total_messages // total_dialogs if total_dialogs > 0 else 0
        } 