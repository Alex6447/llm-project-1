"""
Клиент для работы с LLM через OpenRouter API
"""

import os
import asyncio
from typing import List, Dict, Optional
from openai import AsyncOpenAI
from loguru import logger

class LLMClient:
    """Клиент для работы с LLM через OpenRouter"""
    
    def __init__(self):
        """Инициализация клиента"""
        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.model = os.getenv("LLM_MODEL", "openai/gpt-3.5-turbo")
        self.temperature = float(os.getenv("LLM_TEMPERATURE", "0.7"))
        self.max_tokens = int(os.getenv("LLM_MAX_TOKENS", "1000"))
        
        if not self.api_key:
            logger.error("OPENROUTER_API_KEY не найден в переменных окружения")
            raise ValueError("OPENROUTER_API_KEY не настроен")
        
        # Инициализируем OpenAI клиент для работы с OpenRouter
        self.client = AsyncOpenAI(
            api_key=self.api_key,
            base_url="https://openrouter.ai/api/v1"
        )
        
        logger.info(f"LLM клиент инициализирован с моделью: {self.model}")
    
    async def generate_response(
        self, 
        messages: List[Dict[str, str]], 
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Генерирует ответ от LLM
        
        Args:
            messages: Список сообщений в формате [{"role": "user", "content": "текст"}]
            max_tokens: Максимальное количество токенов (опционально)
        
        Returns:
            str: Ответ от LLM
        """
        try:
            logger.info(f"Отправка запроса к LLM (модель: {self.model})")
            
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=max_tokens or self.max_tokens
            )
            
            response_text = response.choices[0].message.content
            logger.info(f"Получен ответ от LLM: {len(response_text)} символов")
            
            return response_text
            
        except Exception as e:
            logger.error(f"Ошибка при обращении к LLM: {e}")
            return f"Извините, произошла ошибка при обработке вашего запроса: {str(e)}"
    
    async def test_connection(self) -> bool:
        """
        Тестирует подключение к LLM
        
        Returns:
            bool: True если подключение успешно
        """
        try:
            test_messages = [{"role": "user", "content": "Привет"}]
            response = await self.generate_response(test_messages, max_tokens=10)
            logger.info("✅ Подключение к LLM успешно")
            return True
        except Exception as e:
            logger.error(f"❌ Ошибка подключения к LLM: {e}")
            return False 