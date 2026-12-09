from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from ..db import get_session
from ..models import Deal, DealStatus, User, Transaction, TransactionType, TransactionStatus
from pydantic import BaseModel
from datetime import datetime, timedelta
import uuid

router = APIRouter(prefix="/deals", tags=["deals"])

class DealCreate(BaseModel):
    creator_id: int
    role_creator: str
    category: str
    title: str
    description: str | None = None
    amount_usdt: float
    hold_duration_hours: int = 24
    contractor_id: int | None = None

@app_router_create := router.post("/create")
async def create_deal(payload: DealCreate, session: AsyncSession = Depends(get_session)):
    deal_uuid = str(uuid.uuid4())

    # Определяем покупателя и продавца в зависимости от роли создателя
    buyer_id = payload.creator_id if payload.role_creator == "BUYER" else payload.contractor_id
    seller_id = payload.creator_id if payload.role_creator == "SELLER" else payload.contractor_id

    deal = Deal(
        uuid=deal_uuid,
        creator_id=payload.creator_id,
        buyer_id=buyer_id,
        seller_id=seller_id,
        role_creator=payload.role_creator,
        category=payload.category,
        title=payload.title,
        description=payload.description,
        amount_usdt=payload.amount_usdt,
        commission_usdt=payload.amount_usdt * 0.01, # 1% комиссия
        hold_duration_hours=payload.hold_duration_hours,
        status=DealStatus.CREATED
    )
    session.add(deal)
    await session.commit()
    await session.refresh(deal)
    return {"status": "success", "deal": deal}

@router.get("/user/{user_id}")
async def get_user_deals(user_id: int, session: AsyncSession = Depends(get_session)):
    stmt = select(Deal).where((Deal.buyer_id == user_id) | (Deal.seller_id == user_id))
    res = await session.execute(stmt)
    deals = res.scalars().all()
    return {"deals": deals}
