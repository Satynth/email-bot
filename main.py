import os
import logging
import asyncio
from datetime import datetime, timedelta
from imap_tools import MailBox, A
from dotenv import load_dotenv

from email_extraction import clean_html
from summary_from_llm import create_prompt, get_summary_from_ollama

load_dotenv()

# Telegram imports and config
from aiogram import Bot
TG_TOKEN = os.getenv("TG_TOKEN")
TARGET_USER_ID = int(os.getenv("TG_USER_ID"))
bot = Bot(token=TG_TOKEN)


async def email_checker() -> None:
    """Фоновая задача: проверяет почту каждые 60 секунд."""
    imap_server = os.getenv("EMAIL_IMAP_SERVER")
    email_user = os.getenv("EMAIL_USER")
    email_pass = os.getenv("EMAIL_PASS")

    logging.info("🚀 Email Listener запущен...")

    first_run = True  # Флаг первого запуска

    while True:
        try:
            with MailBox(imap_server).login(email_user, email_pass) as mailbox:
                # При первом запуске - ВСЕ письма за сутки, потом только новые
                one_day_ago = (datetime.now() - timedelta(days=1)).date()

                if first_run:
                    logging.info("📥 Первый запуск: проверяю все письма за сутки...")
                    criteria = A(date_gte=one_day_ago)
                    first_run = False
                else:
                    criteria = A(seen=False, date_gte=one_day_ago)

                for msg in mailbox.fetch(criteria, mark_seen=True):
                    
                    logging.info(f"Получено письмо от: {msg.from_}")
                    
                    # 1. Извлекаем текст
                    if msg.html:
                        clean_body = clean_html(msg.html)
                    else:
                        clean_body = msg.text
                    
                    # 2. Уведомляем пользователя, что письмо пришло и обрабатывается
                    wait_msg = await bot.send_message(
                        TARGET_USER_ID, 
                        f"📩 <b>Новое письмо:</b> {msg.subject}\n⏳ Читаю и анализирую..."
                    )

                    # 3. Генерируем саммари через Ollama
                    prompt = create_prompt(msg.from_, msg.subject, clean_body)
                    summary = await get_summary_from_ollama(prompt)

                    # 4. Редактируем сообщение с результатом
                    result_text = (
                        f"📧 <b>От:</b> {msg.from_}\n"
                        f"📝 <b>Тема:</b> {msg.subject}\n"
                        f"{'-'*20}\n"
                        f"{summary}"
                    )
                    await bot.edit_message_text(
                        text=result_text, 
                        chat_id=TARGET_USER_ID, 
                        message_id=wait_msg.message_id, 
                        parse_mode="HTML"
                    )

        except Exception as e:
            logging.error(f"Ошибка при проверке почты: {e}")
        
        # Ждем 60 секунд перед следующей проверкой
        await asyncio.sleep(60)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(email_checker())
