import uuid
from decimal import Decimal
from datetime import datetime, timedelta
from sqlalchemy import select, or_, update
from sqlalchemy.ext.asyncio import AsyncSession
from .models import (
    User, UserStatus, Deal, DealStatus, DealRole, DealCategory,
    DealTemplate, Transaction, TransactionType, TransactionStatus,
    Review, Report, ReportStatus
)
from .config import settings

async def get_or_create_user(
    session: AsyncSession,
    telegram_id: int,
    username: str | None = None,
    full_name: str | None = None,
    referrer_tg_id: int | None = None
) -> User:
    stmt = select(User).where(User.telegram_id == telegram_id)
    res = await session.execute(stmt)
    user = res.scalar_one_or_none()

    if not user:
        referrer_id = None
        if referrer_tg_id and referrer_tg_id != telegram_id:
            ref_stmt = select(User.id).where(User.telegram_id == referrer_tg_id)
            ref_res = await session.execute(ref_stmt)
            referrer_id = ref_res.scalar_one_or_none()

        is_admin = 1 if telegram_id in settings.admin_ids_list else 0
        user = User(
            telegram_id=telegram_id,
            username=username,
            full_name=full_name,
            is_admin=is_admin,
            referrer_id=referrer_id,
            balance_usdt=Decimal("0.0"),
            frozen_balance_usdt=Decimal("0.0"),
            insurance_deposit_usdt=Decimal("0.0"),
            status=UserStatus.NEWBIE
        )
        session.add(user)
        await session.commit()
        await session.refresh(user)
    else:
        # Обновляем юзернейм и имя, если изменились
        changed = False
        if username and user.username != username:
            user.username = username
            changed = True
        if full_name and user.full_name != full_name:
            user.full_name = full_name
            changed = True
        if telegram_id in settings.admin_ids_list and not user.is_admin:
            user.is_admin = 1
            changed = True
        if changed:
            await session.commit()

    return user

async def find_user_by_query(session: AsyncSession, query: str) -> User | None:
    query = query.strip()
    if query.startswith("@"):
        query = query[1:]

    if query.isdigit():
        stmt = select(User).where(or_(User.telegram_id == int(query), User.id == int(query)))
    else:
        stmt = select(User).where(User.username.ilike(query))

    res = await session.execute(stmt)
    return res.scalar_one_or_none()

async def create_deal_in_db(
    session: AsyncSession,
    creator_user: User,
    role: str,
    category: str,
    contractor_query: str,
    title: str,
    amount: Decimal,
    hold_hours: int
) -> tuple[Deal, User | None]:
    deal_uuid = str(uuid.uuid4())[:8]

    contractor = await find_user_by_query(session, contractor_query)
    contractor_id = contractor.id if contractor else None

    if role == "BUYER":
        buyer_id = creator_user.id
        seller_id = contractor_id
        role_enum = DealRole.BUYER
    else:
        buyer_id = contractor_id
        seller_id = creator_user.id
        role_enum = DealRole.SELLER

    cat_map = {
        "EXCHANGE": DealCategory.EXCHANGE,
        "P2P": DealCategory.P2P,
        "SERVICES": DealCategory.SERVICES,
        "GOODS": DealCategory.GOODS
    }
    cat_enum = cat_map.get(category.upper(), DealCategory.SERVICES)

    commission = amount * Decimal("0.01") # 1%

    deal = Deal(
        uuid=deal_uuid,
        creator_id=creator_user.id,
        buyer_id=buyer_id,
        seller_id=seller_id,
        role_creator=role_enum,
        category=cat_enum,
        title=title,
        amount_usdt=amount,
        commission_usdt=commission,
        hold_duration_hours=hold_hours,
        status=DealStatus.CREATED
    )
    session.add(deal)
    await session.commit()
    await session.refresh(deal)
    return deal, contractor

async def get_user_deals_list(session: AsyncSession, user_id: int):
    stmt = select(Deal).where(
        or_(Deal.creator_id == user_id, Deal.buyer_id == user_id, Deal.seller_id == user_id)
    ).order_by(Deal.created_at.desc())
    res = await session.execute(stmt)
    return res.scalars().all()

async def update_user_balance(
    session: AsyncSession,
    user_id: int,
    amount: Decimal,
    is_deposit: bool = True,
    comment: str = "Ручное начисление"
) -> User | None:
    stmt = select(User).where(User.id == user_id).with_for_update()
    res = await session.execute(stmt)
    user = res.scalar_one_or_none()
    if not user:
        return None

    if is_deposit:
        user.balance_usdt += amount
        tx_type = TransactionType.ADMIN_ADD
    else:
        if user.balance_usdt < amount:
            user.balance_usdt = Decimal("0.0")
        else:
            user.balance_usdt -= amount
        tx_type = TransactionType.ADMIN_SUB

    tx = Transaction(
        user_id=user.id,
        type=tx_type,
        amount=amount,
        status=TransactionStatus.SUCCESS,
        comment=comment
    )
    session.add(tx)
    await session.commit()
    await session.refresh(user)
    return user

async def get_platform_stats(session: AsyncSession):
    from sqlalchemy import func
    users_count = (await session.execute(select(func.count(User.id)))).scalar() or 0
    deals_count = (await session.execute(select(func.count(Deal.id)))).scalar() or 0
    active_deals = (await session.execute(
        select(func.count(Deal.id)).where(Deal.status.in_([DealStatus.IN_PROGRESS, DealStatus.ON_HOLD]))
    )).scalar() or 0
    dispute_deals = (await session.execute(
        select(func.count(Deal.id)).where(Deal.status == DealStatus.DISPUTE)
    )).scalar() or 0
    total_volume = (await session.execute(select(func.sum(Deal.amount_usdt)))).scalar() or 0

    return {
        "users": users_count,
        "deals": deals_count,
        "active": active_deals,
        "disputes": dispute_deals,
        "volume": float(total_volume)
    }
