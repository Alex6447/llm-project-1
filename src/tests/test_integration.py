"""
Интеграционные тесты для диалоговой системы
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from aiogram.types import Message, User, Chat

from bot.dialogs import DialogManager
from llm.client import LLMClient
from llm.prompt import get_system_prompt


class TestDialogSystemIntegration:
    """Интеграционные тесты диалоговой системы"""
    
    @pytest.fixture
    def dialog_manager(self):
        """Создает DialogManager для тестов"""
        return DialogManager(max_history_messages=10)
    
    @pytest.fixture
    def mock_llm_client(self):
        """Создает мок LLM клиента"""
        with patch('openai.AsyncOpenAI') as mock_openai:
            mock_client = AsyncMock()
            mock_openai.return_value = mock_client
            
            # Мокаем ответ от OpenAI
            mock_response = MagicMock()
            mock_response.choices = [MagicMock()]
            mock_response.choices[0].message.content = "Тестовый ответ от LLM"
            mock_client.chat.completions.create.return_value = mock_response
            
            yield mock_client
    
    @pytest.mark.asyncio
    async def test_full_dialog_flow(self, dialog_manager, mock_llm_client):
        """Тест полного потока диалога"""
        chat_id = 123
        user_id = 456
        
        # Симулируем начало диалога
        dialog_manager.add_message(chat_id, user_id, "system", get_system_prompt())
        
        # Симулируем сообщение пользователя
        user_message = "Привет, как дела?"
        dialog_manager.add_message(chat_id, user_id, "user", user_message)
        
        # Получаем историю для LLM
        messages = dialog_manager.get_messages_for_llm(chat_id, user_id)
        
        # Проверяем структуру сообщений
        assert len(messages) == 2
        assert messages[0]["role"] == "system"
        assert messages[1]["role"] == "user"
        assert messages[1]["content"] == user_message
        
        # Симулируем ответ LLM
        llm_response = "Здравствуйте! У меня все хорошо, спасибо что спросили. Чем могу помочь?"
        dialog_manager.add_message(chat_id, user_id, "assistant", llm_response)
        
        # Проверяем, что диалог сохранился
        dialog = dialog_manager.get_dialog(chat_id, user_id)
        assert len(dialog.messages) == 3
        assert dialog.messages[-1].content == llm_response
    
    @pytest.mark.asyncio
    async def test_context_preservation(self, dialog_manager, mock_llm_client):
        """Тест сохранения контекста в диалоге"""
        chat_id = 123
        user_id = 456
        
        # Начинаем диалог
        dialog_manager.add_message(chat_id, user_id, "system", get_system_prompt())
        
        # Первое сообщение пользователя
        dialog_manager.add_message(chat_id, user_id, "user", "Меня зовут Иван")
        dialog_manager.add_message(chat_id, user_id, "assistant", "Приятно познакомиться, Иван!")
        
        # Второе сообщение с контекстом
        dialog_manager.add_message(chat_id, user_id, "user", "Как меня зовут?")
        
        # Получаем историю для LLM
        messages = dialog_manager.get_messages_for_llm(chat_id, user_id)
        
        # Проверяем, что контекст сохранен
        assert len(messages) == 4  # system + user + assistant + user
        assert "Иван" in messages[1]["content"]  # Первое сообщение пользователя
        # Второе сообщение пользователя не содержит "Иван", но это нормально
        assert messages[3]["content"] == "Как меня зовут?"  # Второе сообщение пользователя
    
    @pytest.mark.asyncio
    async def test_history_truncation_integration(self, dialog_manager):
        """Тест обрезки истории в интеграции"""
        chat_id = 123
        user_id = 456
        
        # Добавляем системное сообщение
        dialog_manager.add_message(chat_id, user_id, "system", get_system_prompt())
        
        # Добавляем много сообщений
        for i in range(15):
            dialog_manager.add_message(chat_id, user_id, "user", f"Сообщение {i}")
            dialog_manager.add_message(chat_id, user_id, "assistant", f"Ответ {i}")
        
        # Проверяем, что история обрезана
        dialog = dialog_manager.get_dialog(chat_id, user_id)
        assert len(dialog.messages) <= 10
        
        # Проверяем, что системное сообщение сохранено
        system_messages = [msg for msg in dialog.messages if msg.role == "system"]
        assert len(system_messages) == 1
    
    @pytest.mark.asyncio
    async def test_multiple_users_isolation(self, dialog_manager):
        """Тест изоляции диалогов разных пользователей"""
        user1_chat = 123
        user1_id = 456
        user2_chat = 789
        user2_id = 101
        
        # Добавляем сообщения для первого пользователя
        dialog_manager.add_message(user1_chat, user1_id, "user", "Привет от первого пользователя")
        dialog_manager.add_message(user1_chat, user1_id, "assistant", "Ответ первому пользователю")
        
        # Добавляем сообщения для второго пользователя
        dialog_manager.add_message(user2_chat, user2_id, "user", "Привет от второго пользователя")
        dialog_manager.add_message(user2_chat, user2_id, "assistant", "Ответ второму пользователю")
        
        # Проверяем изоляцию
        user1_messages = dialog_manager.get_messages_for_llm(user1_chat, user1_id)
        user2_messages = dialog_manager.get_messages_for_llm(user2_chat, user2_id)
        
        assert len(user1_messages) == 2
        assert len(user2_messages) == 2
        assert user1_messages[0]["content"] != user2_messages[0]["content"]
    
    @pytest.mark.asyncio
    async def test_dialog_clear_integration(self, dialog_manager):
        """Тест очистки диалога в интеграции"""
        chat_id = 123
        user_id = 456
        
        # Создаем диалог с сообщениями
        dialog_manager.add_message(chat_id, user_id, "system", get_system_prompt())
        dialog_manager.add_message(chat_id, user_id, "user", "Старое сообщение")
        dialog_manager.add_message(chat_id, user_id, "assistant", "Старый ответ")
        
        # Очищаем диалог
        dialog_manager.clear_dialog(chat_id, user_id)
        
        # Проверяем, что диалог очищен
        dialog_key = f"{chat_id}_{user_id}"
        assert dialog_key not in dialog_manager.dialogs
        
        # Создаем новый диалог
        dialog_manager.add_message(chat_id, user_id, "system", get_system_prompt())
        dialog_manager.add_message(chat_id, user_id, "user", "Новое сообщение")
        
        # Проверяем, что новый диалог создан
        messages = dialog_manager.get_messages_for_llm(chat_id, user_id)
        assert len(messages) == 2
        assert messages[1]["content"] == "Новое сообщение"


class TestErrorHandling:
    """Тесты обработки ошибок"""
    
    @pytest.mark.asyncio
    async def test_llm_error_handling(self):
        """Тест обработки ошибок LLM"""
        with patch.dict('os.environ', {'OPENROUTER_API_KEY': 'test_key'}):
            with patch('openai.AsyncOpenAI') as mock_openai:
                mock_client = AsyncMock()
                mock_openai.return_value = mock_client
                
                # Симулируем ошибку LLM
                mock_client.chat.completions.create.side_effect = Exception("LLM Error")
                
                client = LLMClient()
                response = await client.generate_response([
                    {"role": "user", "content": "Привет"}
                ])
                
                # Проверяем, что ошибка обработана
                assert "ошибка" in response.lower()
    
    @pytest.mark.asyncio
    async def test_dialog_manager_error_handling(self):
        """Тест обработки ошибок DialogManager"""
        dialog_manager = DialogManager(max_history_messages=5)
        
        # Тестируем с некорректными данными
        try:
            dialog_manager.add_message(None, None, "invalid_role", "")
            # Не должно вызывать исключение
        except Exception as e:
            pytest.fail(f"DialogManager должен обрабатывать некорректные данные: {e}")


if __name__ == "__main__":
    pytest.main([__file__, "-v"]) 