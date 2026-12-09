from datetime import datetime
from sqlalchemy import (
    Column, Integer, BigInteger, String, Numeric, Float,
    DateTime, ForeignKey, Enum, Text
)
import enum
from .db import Base

class UserStatus(str, enum.Enum):
    NEWBIE = "NEWBIE"
    VERIFIED = "VERIFIED"
    SCAMMER = "SCAMMER"
    BANNED = "BANNED"

class DealRole(str, enum.Enum):
    BUYER = "BUYER"
    SELLER = "SELLER"

class DealCategory(str, enum.Enum):
    EXCHANGE = "EXCHANGE"
    P2P = "P2P"
    SERVICES = "SERVICES"
    GOODS = "GOODS"

class DealStatus(str, enum.Enum):
    CREATED = "CREATED"
    WAITING_PAYMENT = "WAITING_PAYMENT"
    IN_PROGRESS = "IN_PROGRESS"
    ON_HOLD = "ON_HOLD"
    COMPLETED = "COMPLETED"
    DISPUTE = "DISPUTE"
    CANCELLED = "CANCELLED"

class TransactionType(str, enum.Enum):
    DEPOSIT = "DEPOSIT"
    WITHDRAW = "WITHDRAW"
    DEAL_LOCK = "DEAL_LOCK"
    DEAL_RELEASE = "DEAL_RELEASE"
    EXCHANGE = "EXCHANGE"
    DEPOSIT_INSURANCE = "DEPOSIT_INSURANCE"
    REFERRAL = "REFERRAL"
    ADMIN_ADD = "ADMIN_ADD"
    ADMIN_SUB = "ADMIN_SUB"

class TransactionStatus(str, enum.Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"

class ReportStatus(str, enum.Enum):
    PENDING = "PENDING"
    VERIFIED_SCAMMER = "VERIFIED_SCAMMER"
    REJECTED = "REJECTED"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    telegram_id = Column(BigInteger, unique=True, index=True, nullable=False)
    username = Column(String(255), unique=True, nullable=True)
    full_name = Column(String(255), nullable=True)
    avatar_url = Column(String(512), nullable=True)
    balance_usdt = Column(Numeric(18, 4), default=0.0)
    frozen_balance_usdt = Column(Numeric(18, 4), default=0.0)
    insurance_deposit_usdt = Column(Numeric(18, 4), default=0.0)
    rating_stars = Column(Float, default=5.0)
    completed_deals_count = Column(Integer, default=0)
    status = Column(Enum(UserStatus), default=UserStatus.NEWBIE)
    is_admin = Column(Integer, default=0)
    theme = Column(String(64), default="violet_neon")
    haptic_enabled = Column(Integer, default=1)
    sound_enabled = Column(Integer, default=1)
    referrer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class DealTemplate(Base):
    __tablename__ = "deal_templates"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type = Column(Enum(DealRole), nullable=False)
    title = Column(String(255), nullable=False)
    category = Column(Enum(DealCategory), nullable=False)
    default_conditions = Column(Text, nullable=True)
    default_hold_hours = Column(Integer, default=24)

class Deal(Base):
    __tablename__ = "deals"
    id = Column(Integer, primary_key=True)
    uuid = Column(String(36), unique=True, index=True, nullable=False)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    buyer_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    seller_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    role_creator = Column(Enum(DealRole), nullable=False)
    category = Column(Enum(DealCategory), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    amount_usdt = Column(Numeric(18, 4), nullable=False)
    commission_usdt = Column(Numeric(18, 4), default=0.0)
    hold_duration_hours = Column(Integer, default=24)
    hold_until = Column(DateTime, nullable=True)
    status = Column(Enum(DealStatus), default=DealStatus.CREATED)
    admin_comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    type = Column(Enum(TransactionType), nullable=False)
    amount = Column(Numeric(18, 4), nullable=False)
    currency = Column(String(10), default="USDT")
    payment_method = Column(String(64), nullable=True)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.SUCCESS)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True)
    deal_id = Column(Integer, ForeignKey("deals.id"), nullable=False)
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    stars = Column(Integer, nullable=False)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True)
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    suspect_telegram_id = Column(BigInteger, nullable=True)
    suspect_username = Column(String(255), nullable=True)
    reason = Column(Text, nullable=False)
    proofs_text = Column(Text, nullable=True)
    status = Column(Enum(ReportStatus), default=ReportStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)
