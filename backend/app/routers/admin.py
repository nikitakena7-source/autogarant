from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..db import get_session
from ..models import User, Deal, DealStatus, Transaction, TransactionType, TransactionStatus
from ..config import settings
from pydantic import BaseModel
from decimal import Decimal

router = APIRouter(prefix="/admin", tags=["admin"])

class BalanceAction(BaseModel):
    user_id: int
    amount: float
    reason: str | None = None

@router.post("/balance/add")
async def admin_add_balance(payload: BalanceAction, session: AsyncSession = Depends(get_session)):
    stmt = select(User).where(User.id == payload.user_id)
    res = await session.execute(stmt)
    user = res.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.balance_usdt += Decimal(str(payload.amount))

    tx = Transaction(
        user_id=user.id,
        type=TransactionType.ADMIN_ADD,
        amount=payload.amount,
        status=TransactionStatus.SUCCESS,
        comment=payload.reason or "System deposit by admin"
    )
    session.add(tx)
    await session.commit()
    return {"status": "success", "new_balance": user.balance_usdt}

@router.get("/deals/disputed")
async def get_disputed_deals(session: AsyncSession = Depends(get_session)):
    stmt = select(Deal).where(Deal.status == DealStatus.DISPUTE)
    res = await session.execute(stmt)
    return res.scalars().all()

@router.post("/deals/{deal_uuid}/resolve")
async def resolve_deal(deal_uuid: str, winner_role: str, session: AsyncSession = Depends(get_session)):
    stmt = select(Deal).where(Deal.uuid == deal_uuid)
    res = await session.execute(stmt)
    deal = res.scalar_one_or_none()

    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")

    # Логика завершения спора...
    # (здесь будет перевод средств победителю)
    deal.status = DealStatus.COMPLETED
    await session.commit()
    return {"status": "resolved", "deal_status": deal.status}
