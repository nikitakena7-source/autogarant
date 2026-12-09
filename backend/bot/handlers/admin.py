import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from decimal import Decimal
from backend.app.db import async_session_factory
from backend.app.crud import get_platform_stats, update_user_balance, find_user_by_query
import os

router = Router()
ADMIN_IDS = [int(i.strip()) for i in os.getenv("ADMIN_IDS", "123456789").split(",") if i.strip()]

@router.callback_query(F.data == "admin_stats")
async def show_admin_stats(callback: types.CallbackQuery):
    if callback.from_user.id not in ADMIN_IDS: return

    async with async_session_factory() as session:
        stats = await get_platform_stats(session)

    text = (
        f"👑 <b>Статистика платформы</b>\n\n"
        f"👥 Всего пользователей: <b>{stats['users']}</b>\n"
        f"🤝 Всего сделок: <b>{stats['deals']}</b>\n"
        f"🕒 Активных сделок: <b>{stats['active']}</b>\n"
        f"⚖️ Споров: <b>{stats['disputes']}</b>\n"
        f"💰 Оборот: <b>{stats['volume']:.2f} USDT</b>"
    )
    await callback.message.edit_text(text, reply_markup=back_admin_kb(), parse_mode="HTML")

def back_admin_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Назад в админку", callback_data="admin_menu")]
    ])

@router.callback_query(F.data == "admin_menu")
async def admin_menu_cb(callback: types.CallbackQuery):
    if callback.from_user.id not in ADMIN_IDS: return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📊 Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton(text="👥 Пользователи", callback_data="admin_users")],
        [InlineKeyboardButton(text="⚖️ Активные споры", callback_data="admin_deals")],
        [InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu")]
    ])
    await callback.message.edit_text("👑 <b>Панель Администратора</b>", reply_markup=kb, parse_mode="HTML")

@router.callback_query(F.data == "admin_users")
async def admin_users_search(callback: types.CallbackQuery):
    if callback.from_user.id not in ADMIN_IDS: return
    await callback.message.edit_text(
        "👥 <b>Поиск пользователя (Админ)</b>\n\nВведите ID или @username для управления балансом и статусом:",
        reply_markup=back_admin_kb(),
        parse_mode="HTML"
    )
