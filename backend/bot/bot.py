import asyncio
import logging
import sys
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from dotenv import load_dotenv

# Загружаем настройки
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = [int(i.strip()) for i in os.getenv("ADMIN_IDS", "").split(",") if i.strip()]
WEBAPP_URL = os.getenv("WEBAPP_URL", "https://google.com")

# Импортируем наши обработчики
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from .handlers import deal_fsm, admin as admin_handlers, main_handlers


logging.basicConfig(level=logging.INFO, stream=sys.stdout)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Подключаем роутеры (обработчики кнопок)
dp.include_router(deal_fsm.router)
dp.include_router(admin_handlers.router)
dp.include_router(main_handlers.router)

def get_main_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 Открыть приложение", web_app=WebAppInfo(url=WEBAPP_URL))],
        [InlineKeyboardButton(text="🤝 Создать сделку", callback_data="create_deal"), InlineKeyboardButton(text="🔍 Поиск пользователя", callback_data="search_user")],
        [InlineKeyboardButton(text="👤 Мой профиль", callback_data="profile"), InlineKeyboardButton(text="📋 Шаблоны", callback_data="templates")],
        [InlineKeyboardButton(text="💰 Кошелек и Депозит", callback_data="wallet"), InlineKeyboardButton(text="🔗 Рефералы", callback_data="referral")],
        [InlineKeyboardButton(text="🚨 Забанить скамера", callback_data="report_scammer")]
    ])

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user = message.from_user
    welcome_text = (
        f"👋 Привет, <b>{user.full_name}</b>!\n\n"
        f"🛡 <b>AutoGarant 24/7</b> — круглосуточная безопасная эскроу-платформа.\n"
        f"Ваш ID: <code>{user.id}</code>\n\n"
        f"Используйте кнопки ниже для работы с сервисом."
    )
    await message.answer(welcome_text, reply_markup=get_main_keyboard(), parse_mode="HTML")

@dp.message(Command("admin"))
async def cmd_admin(message: types.Message):
    if message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ У вас нет прав администратора.")
        return

    admin_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👥 Управление пользователями", callback_data="admin_users")],
        [InlineKeyboardButton(text="⚖️ Активные споры", callback_data="admin_deals")],
        [InlineKeyboardButton(text="🏠 В меню", callback_data="main_menu")]
    ])
    await message.answer("👑 <b>Панель Администратора</b>", reply_markup=admin_kb, parse_mode="HTML")

@dp.callback_query(F.data == "main_menu")
async def back_to_menu(callback: types.CallbackQuery):
    user = callback.from_user
    welcome_text = (
        f"👋 Привет, <b>{user.full_name}</b>!\n\n"
        f"🛡 <b>AutoGarant 24/7</b> — круглосуточная безопасная эскроу-платформа.\n"
        f"Ваш ID: <code>{user.id}</code>\n\n"
        f"Используйте кнопки ниже для работы с сервисом."
    )
    await callback.message.edit_text(welcome_text, reply_markup=get_main_keyboard(), parse_mode="HTML")

# Обработка всех остальных нажатий, чтобы не "крутились"
@dp.callback_query()
async def global_callback_handler(callback: types.CallbackQuery):
    await callback.answer("В разработке...")

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
