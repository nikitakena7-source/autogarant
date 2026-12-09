import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from decimal import Decimal
from backend.app.db import async_session_factory
from backend.app.crud import get_or_create_user, create_deal_in_db, find_user_by_query

router = Router()

class DealCreation(StatesGroup):
    choosing_role = State()
    choosing_category = State()
    entering_contractor = State()
    entering_title = State()
    entering_amount = State()
    entering_hold = State()
    confirming = State()

def get_back_kb(prev_state_data: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⬅️ Назад", callback_data=prev_state_data),
         InlineKeyboardButton(text="🏠 В меню", callback_data="main_menu")]
    ])

@router.callback_query(F.data == "create_deal")
async def start_deal_creation(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛒 Я Покупатель", callback_data="role_BUYER")],
        [InlineKeyboardButton(text="💰 Я Продавец", callback_data="role_SELLER")],
        [InlineKeyboardButton(text="🏠 В главное меню", callback_data="main_menu")]
    ])
    await callback.message.edit_text("🤝 <b>Создание сделки</b>\n\nВыберите вашу роль в сделке:", reply_markup=kb, parse_mode="HTML")
    await state.set_state(DealCreation.choosing_role)

@router.callback_query(DealCreation.choosing_role, F.data.startswith("role_"))
async def choose_category(callback: types.CallbackQuery, state: FSMContext):
    role = callback.data.split("_")[1]
    await state.update_data(role=role)

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💱 Обмен", callback_data="cat_EXCHANGE"), InlineKeyboardButton(text="🤝 P2P", callback_data="cat_P2P")],
        [InlineKeyboardButton(text="🛠 Услуги", callback_data="cat_SERVICES"), InlineKeyboardButton(text="📦 Товары", callback_data="cat_GOODS")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="create_deal")]
    ])
    await callback.message.edit_text("📂 <b>Выберите категорию сделки:</b>", reply_markup=kb, parse_mode="HTML")
    await state.set_state(DealCreation.choosing_category)

@router.callback_query(DealCreation.choosing_category, F.data.startswith("cat_"))
async def enter_contractor(callback: types.CallbackQuery, state: FSMContext):
    category = callback.data.split("_")[1]
    await state.update_data(category=category)

    await callback.message.edit_text(
        "👤 <b>Введите контрагента:</b>\n\nОтправьте текстом @username или Telegram ID пользователя, с которым вы совершаете сделку.",
        reply_markup=get_back_kb("role_BACK"), # We'll handle BACK in message handler too or just use buttons
        parse_mode="HTML"
    )
    await state.set_state(DealCreation.entering_contractor)

@router.message(DealCreation.entering_contractor)
async def process_contractor(message: types.Message, state: FSMContext):
    query = message.text.strip()
    async with async_session_factory() as session:
        user = await find_user_by_query(session, query)
        if not user:
            await message.answer("❌ Пользователь не найден в базе. Попробуйте другой ID или юзернейм.")
            return

    await state.update_data(contractor=query)
    await message.answer(
        f"✅ Контрагент: <b>{user.full_name}</b>\n\n📦 <b>Введите название товара/услуги:</b>",
        parse_mode="HTML"
    )
    await state.set_state(DealCreation.entering_title)

@router.message(DealCreation.entering_title)
async def process_title(message: types.Message, state: FSMContext):
    await state.update_data(title=message.text.strip())
    await message.answer("💰 <b>Введите сумму сделки (в USDT):</b>", parse_mode="HTML")
    await state.set_state(DealCreation.entering_amount)

@router.message(DealCreation.entering_amount)
async def process_amount(message: types.Message, state: FSMContext):
    try:
        amount = Decimal(message.text.replace(",", ".").strip())
        if amount <= 0: raise ValueError()
    except:
        await message.answer("❌ Введите корректное число (например: 150.50)")
        return

    await state.update_data(amount=float(amount))
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⚡ Без холда", callback_data="hold_0")],
        [InlineKeyboardButton(text="🕒 24 часа", callback_data="hold_24"), InlineKeyboardButton(text="📅 3 дня", callback_data="hold_72")],
        [InlineKeyboardButton(text="📅 4 дня", callback_data="hold_96"), InlineKeyboardButton(text="⌨️ Свой срок", callback_data="hold_custom")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_to_title")]
    ])
    await message.answer("⏳ <b>Выберите срок холда (заморозки):</b>\n\nСредства будут выплачены продавцу автоматически после этого срока, если вы не откроете спор.", reply_markup=kb, parse_mode="HTML")
    await state.set_state(DealCreation.entering_hold)

@router.callback_query(DealCreation.entering_hold, F.data.startswith("hold_"))
async def finish_params(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    hold_val = callback.data.split("_")[1]

    if hold_val == "custom":
        await callback.message.edit_text("Введите количество часов холда (целое число):")
        return

    hold_hours = int(hold_val)
    await state.update_data(hold_hours=hold_hours)

    # Итоговая карточка
    data = await state.get_data()
    amount = Decimal(str(data['amount']))
    comm = amount * Decimal("0.01")
    total = amount + (comm if data['role'] == 'BUYER' else 0)

    summary = (
        "📊 <b>Проверьте данные сделки:</b>\n\n"
        f"🔹 Роль: <b>{'Покупатель' if data['role'] == 'BUYER' else 'Продавец'}</b>\n"
        f"🔹 Категория: <b>{data['category']}</b>\n"
        f"🔹 Контрагент: <b>{data['contractor']}</b>\n"
        f"🔹 Товар: <b>{data['title']}</b>\n"
        f"🔹 Сумма: <b>{amount} USDT</b>\n"
        f"🔹 Комиссия (1%): <b>{comm} USDT</b>\n"
        f"🔹 Холд: <b>{hold_hours} ч.</b>\n\n"
        f"💵 К оплате/зачислению: <b>{total} USDT</b>"
    )

    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_deal_final")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="main_menu")]
    ])
    await callback.message.edit_text(summary, reply_markup=kb, parse_mode="HTML")
    await state.set_state(DealCreation.confirming)

@router.callback_query(DealCreation.confirming, F.data == "confirm_deal_final")
async def db_create_deal(callback: types.CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_tg_id = callback.from_user.id

    async with async_session_factory() as session:
        user = await get_or_create_user(session, user_tg_id)
        deal, contractor = await create_deal_in_db(
            session, user, data['role'], data['category'],
            data['contractor'], data['title'], Decimal(str(data['amount'])),
            data['hold_hours']
        )

    await callback.message.edit_text(
        f"🎉 <b>Сделка успешно создана!</b>\n\nID сделки: <code>{deal.uuid}</code>\n"
        f"Статус: <b>Ожидание оплаты</b>\n\n"
        "Вы можете отслеживать её в приложении или через меню.",
        parse_mode="HTML"
    )
    await state.clear()

    # Можно отправить уведомление контрагенту, если он есть
    if contractor:
        from ..bot import bot
        try:
            await bot.send_message(
                contractor.telegram_id,
                f"🤝 С вами хотят совершить сделку: <b>{data['title']}</b> на <b>{data['amount']} USDT</b>.\n"
                f"Откройте приложение, чтобы принять её."
            )
        except: pass
