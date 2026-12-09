from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..db import get_session
from ..models import User, Transaction, TransactionType, TransactionStatus
from decimal import Decimal

router = APIRouter(prefix="/wallet", tags=["wallet"])

@router.get("/balance/{user_id}")
async def get_balance(user_id: int, session: AsyncSession = Depends(get_session)):
    stmt = select(User).where(User.id == user_id)
    res = await session.execute(stmt)
    user = res.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "balance": user.balance_usdt,
        "frozen": user.frozen_balance_usdt,
        "insurance": user.insurance_deposit_usdt
    }
