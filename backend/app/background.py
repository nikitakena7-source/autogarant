from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from sqlalchemy import select
from .db import async_session_factory
from .models import Deal, DealStatus, User, Transaction, TransactionType, TransactionStatus

scheduler = AsyncIOScheduler()

async def process_auto_unhold_deals():
    """
    Проверяет сделки в статусе ON_HOLD, у которых истек таймер холда,
    и автоматически завершает их в пользу продавца.
    """
    async with async_session_factory() as session:
        now = datetime.utcnow()
        stmt = select(Deal).where(
            Deal.status == DealStatus.ON_HOLD,
            Deal.hold_until <= now
        )
        result = await session.execute(stmt)
        deals_to_unhold = result.scalars().all()

        for deal in deals_to_unhold:
            # Блокировка сделки и продавца
            seller_stmt = select(User).where(User.id == deal.seller_id).with_for_update()
            seller_res = await session.execute(seller_stmt)
            seller = seller_res.scalar_one_or_none()

            if seller:
                seller.balance_usdt += deal.amount_usdt
                deal.status = DealStatus.COMPLETED

                # Создание записи о транзакции
                tx = Transaction(
                    user_id=seller.id,
                    type=TransactionType.DEAL_RELEASE,
                    amount=deal.amount_usdt,
                    status=TransactionStatus.SUCCESS,
                    comment=f"Автоматическая разморозка холда по сделке #{deal.uuid}"
                )
                session.add(tx)

        await session.commit()

def start_scheduler():
    scheduler.add_job(process_auto_unhold_deals, 'interval', minutes=1)
    scheduler.start()
