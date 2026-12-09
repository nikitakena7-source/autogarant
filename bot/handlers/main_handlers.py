import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from aiogram import Router, types, F
from aiogram.filters import CommandObject, Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from backend.app.db import async_session_factory
from backend.app.crud import get_or_create_user, find_user_by_query

router = Router()

def back_menu_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu")]
    ])

@router.callback_query(F.data == "profile")
async def show_profile(callback: types.CallbackQuery):
    user_tg = callback.from_user
    async with async_session_factory() as session:
        user = await get_or_create_user(session, user_tg.id, user_tg.username, user_tg.full_name)

        text = (
            f"👤 <b>Профиль пользователя</b>\n\n"
            f"🆔 ID: <code>{user.telegram_id}</code>\n"
            f"👤 Имя: <b>{user.full_name or 'Не указано'}</b>\n"
            f"🏷 Юзернейм: <b>@{user.username or 'нет'}</b>\n"
            f"⭐ Рейтинг: <b>{user.rating_stars} / 5.0</b>\n"
            f"🛡 Статус: <b>{user.status.value if hasattr(user.status, 'value') else user.status}</b>\n"
            f"🤝 Успешных сделок: <b>{user.completed_deals_count}</b>\n\n"
            f"💰 Баланс: <b>{user.balance_usdt} USDT</b>\n"
            f"🔒 Заморожено: <b>{user.frozen_balance_usdt} USDT</b>\n"
            f"🛡 Страховой депозит: <b>{user.insurance_deposit_usdt} USDT</b>"
        )
        await callback.message.edit_text(text, reply_markup=back_menu_kb(), parse_mode="HTML")

@router.callback_query(F.data == "wallet")
async def show_wallet(callback: types.CallbackQuery):
    user_tg = callback.from_user
    async with async_session_factory() as session:
        user = await get_or_create_user(session, user_tg.id, user_tg.username, user_tg.full_name)

        text = (
            f"💰 <b>Кошелек и Депозит</b>\n\n"
            f"💵 Доступный баланс: <b>{user.balance_usdt} USDT</b>\n"
            f"🔒 В холде (сделки): <b>{user.frozen_balance_usdt} USDT</b>\n"
            f"🛡 Страховой депозит: <b>{user.insurance_deposit_usdt} USDT</b>\n\n"
            f"Используйте кнопки ниже для операций с финансами:"
        )
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="➕ Пополнить баланс", callback_data="deposit_usdt"),
             InlineKeyboardButton(text="📤 Вывести средства", callback_data="withdraw_usdt")],
            [InlineKeyboardButton(text="🛡 Пополнить страховой депозит", callback_data="insurance_topup")],
            [InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu")]
        ])
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")

@router.callback_query(F.data == "referral")
async def show_referral(callback: types.CallbackQuery):
    user_tg = callback.from_user
    bot_info = await callback.bot.get_me()
    ref_link = f"https://t.me/{bot_info.username}?start=ref_{user_tg.id}"

    text = (
        f"🔗 <b>Реферальная программа</b>\n\n"
        f"Зарабатывайте 20% от комиссии сервиса с каждой сделки ваших рефералов!\n\n"
        f"Ваша реферальная ссылка:\n<code>{ref_link}</code>"
    )
    await callback.message.edit_text(text, reply_markup=back_menu_kb(), parse_mode="HTML")

@router.callback_query(F.data == "search_user")
async def search_prompt(callback: types.CallbackQuery):
    text = "🔍 <b>Поиск пользователя</b>\n\nДля проверки репутации отправьте в чат @username или Telegram ID."
    await callback.message.edit_text(text, reply_markup=back_menu_kb(), parse_mode="HTML")

@router.callback_query(F.data == "report_scammer")
async def report_prompt(callback: types.CallbackQuery):
    text = "🚨 <b>Жалоба на скамера</b>\n\nОтправьте логин/ID подозреваемого и доказательства (ссылки на скриншоты/текст)."
    await callback.message.edit_text(text, reply_markup=back_menu_kb(), parse_mode="HTML")
