from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..db import get_session
from ..models import User
from ..utils.telegram_validator import validate_telegram_init_data
from ..config import settings
import json

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/login")
async def login(request: Request, session: AsyncSession = Depends(get_session)):
    data = await request.json()
    init_data = data.get("init_data")

    if not validate_telegram_init_data(init_data):
        raise HTTPException(status_code=403, detail="Invalid Telegram data")

    # Парсим init_data для получения telegram_id
    from urllib.parse import parse_qs
    parsed = parse_qs(init_data)
    user_data = json.loads(parsed['user'][0])
    tg_id = user_data['id']

    # Ищем или создаем пользователя
    stmt = select(User).where(User.telegram_id == tg_id)
    res = await session.execute(stmt)
    user = res.scalar_one_or_none()

    if not user:
        user = User(
            telegram_id=tg_id,
            username=user_data.get('username'),
            full_name=f"{user_data.get('first_name')} {user_data.get('last_name', '')}",
            is_admin=1 if tg_id in settings.admin_ids_list else 0
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)

    return {"user": user, "is_admin": bool(user.is_admin)}
