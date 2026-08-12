from datetime import datetime
from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class TradeTag(Base):
    __tablename__ = "trade_tags"

    trade_id: Mapped[int] = mapped_column(ForeignKey("trades.id"), primary_key=True)
    tag_id: Mapped[int] = mapped_column(ForeignKey("tags.id"), primary_key=True)


class Trade(Base):
    __tablename__ = "trades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    traded_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    symbol: Mapped[str] = mapped_column(String(64), default="")
    direction: Mapped[str] = mapped_column(String(16), default="")
    session: Mapped[str] = mapped_column(String(64), default="")
    bias_htf: Mapped[str] = mapped_column(String(32), default="No Bias")
    market_state: Mapped[str] = mapped_column(String(32), default="")

    entry_price: Mapped[float] = mapped_column(Float, default=0.0)
    sl_price: Mapped[float] = mapped_column(Float, default=0.0)
    tp_price: Mapped[float] = mapped_column(Float, default=0.0)
    exit_price: Mapped[float] = mapped_column(Float, default=0.0)
    risk_amount: Mapped[float] = mapped_column(Float, default=0.0)
    result_pnl: Mapped[float] = mapped_column(Float, default=0.0)
    result_r: Mapped[float] = mapped_column(Float, default=0.0)

    reason_entered: Mapped[str] = mapped_column(Text, default="")
    reason_not_entered: Mapped[str] = mapped_column(Text, default="")
    emotional_state: Mapped[str] = mapped_column(Text, default="")
    notes: Mapped[str] = mapped_column(Text, default="")

    # --- Bias & Market structure checklist ---
    checklist_bias_smt: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_discount: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_premium: Mapped[bool] = mapped_column(Boolean, default=False)

    # --- Setup & entry confirmation checklist ---
    checklist_smt: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_smr: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_smm: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_fvg: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_ob: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_entry_zone: Mapped[bool] = mapped_column(Boolean, default=False)

    # --- Risk & execution checklist ---
    checklist_risk_ok: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_sl_logical: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_exit_plan: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_no_fomo: Mapped[bool] = mapped_column(Boolean, default=False)
    checklist_rules_followed: Mapped[bool] = mapped_column(Boolean, default=False)

    screenshots: Mapped[list["Screenshot"]] = relationship(
        back_populates="trade", cascade="all, delete-orphan"
    )
    tags: Mapped[list["Tag"]] = relationship(
        secondary="trade_tags", back_populates="trades"
    )


class Screenshot(Base):
    __tablename__ = "screenshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    trade_id: Mapped[int] = mapped_column(ForeignKey("trades.id"))
    kind: Mapped[str] = mapped_column(String(32), default="")
    file_path: Mapped[str] = mapped_column(Text, default="")

    trade: Mapped[Trade] = relationship(back_populates="screenshots")


class Tag(Base):
    __tablename__ = "tags"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, index=True)

    trades: Mapped[list[Trade]] = relationship(
        secondary="trade_tags", back_populates="tags"
    )
