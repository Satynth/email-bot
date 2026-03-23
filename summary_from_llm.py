import os
import logging
import traceback
import asyncio
import requests

from typing import Optional

OLLAMA_HOST = "http://localhost:11434"


def create_prompt(sender: str, subject: str, body: str) -> str:
    """Формирует промпт для Ollama."""
    return (
        f"Проанализируй входящее письмо.\n"
        f"От кого: {sender}\n"
        f"Тема: {subject}\n"
        f"Текст письма:\n{body[:4000]}\n\n"
        f"ЗАДАЧА: Напиши краткую выжимку (summary) на русском языке. "
        f"Используй структуру:\n"
        f"1. Суть письма (1-3 предложения)\n"
        f"2. Требуется ли меня какое-то действие"
    )


def _call_ollama_sync(model: str, prompt: str) -> str:
    """Синхронный вызов Ollama API."""
    session = requests.Session()
    session.trust_env = False  # Отключаем прокси из системных настроек
    response = session.post(
        f"{OLLAMA_HOST}/api/chat",
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False
        },
        timeout=120
    )
    response.raise_for_status()
    return response.json()['message']['content']


async def get_summary_from_ollama(prompt: str) -> str:
    """Отправка запроса в локальную LLM."""
    try:
        model = os.getenv("OLLAMA_MODEL")
        logging.info(f"Запрос к Ollama, модель: {model}")

        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, _call_ollama_sync, model, prompt)
        return result
    except Exception as e:
        logging.error(f"Ollama error: {type(e).__name__}: {e}")
        logging.error(traceback.format_exc())
        return f"⚠️ Ollama не отвечает. Проверь что ollama serve запущен."