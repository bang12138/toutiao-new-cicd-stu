from datetime import datetime

from sqlalchemy import DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """所有模型的基类（只放公共配置，不放字段）"""


class TimestampMixin:
    """同时有 created_at / updated_at 的表使用"""
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        comment='创建时间'
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment='更新时间'
    )


class CreatedAtMixin:
    """只有 created_at 的表使用"""
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        comment='创建时间'
    )