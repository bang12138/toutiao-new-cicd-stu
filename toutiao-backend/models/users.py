from datetime import datetime

from sqlalchemy import Enum, ForeignKey, Index, String
from sqlalchemy.dialects.mysql import INTEGER, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base, CreatedAtMixin, TimestampMixin


class User(Base, TimestampMixin):
    """用户信息表 user"""

    __tablename__ = "user"
    __table_args__ = (
        Index("username_UNIQUE", "username", unique=True),
        Index("phone_UNIQUE", "phone", unique=True),
        {"comment": "用户信息表"},
    )

    id: Mapped[int] = mapped_column(INTEGER(unsigned=True), primary_key=True, autoincrement=True, comment="用户ID")
    username: Mapped[str] = mapped_column(String(50), nullable=False, comment="用户名")
    password: Mapped[str] = mapped_column(String(255), nullable=False, comment="密码（加密存储）")
    nickname: Mapped[str | None] = mapped_column(String(50), comment="昵称")
    avatar: Mapped[str | None] = mapped_column(String(255), comment="头像URL")
    gender: Mapped[str | None] = mapped_column(
        Enum("male", "female", "unknown", name="gender"),
        default="unknown",
        server_default="unknown",
        comment="性别",
    )
    bio: Mapped[str | None] = mapped_column(String(500), comment="个人简介")
    phone: Mapped[str | None] = mapped_column(String(20), comment="手机号")

    def __repr__(self) -> str:
        return f"<User id={self.id} username={self.username!r}>"


class UserToken(Base, CreatedAtMixin):
    """用户令牌表 user_token"""

    __tablename__ = "user_token"
    __table_args__ = (
        Index("token_UNIQUE", "token", unique=True),
        Index("fk_user_token_user_idx", "user_id"),
        {"comment": "用户令牌表"},
    )

    id: Mapped[int] = mapped_column(INTEGER(unsigned=True), primary_key=True, autoincrement=True, comment="令牌ID")
    user_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("user.id", ondelete="CASCADE", onupdate="CASCADE"),
        nullable=False,
        comment="用户ID",
    )
    token: Mapped[str] = mapped_column(String(255), nullable=False, comment="令牌值")
    expires_at: Mapped[datetime] = mapped_column(TIMESTAMP, nullable=False, comment="过期时间")

    def __repr__(self) -> str:
        return f"<UserToken id={self.id} user_id={self.user_id} expires_at={self.expires_at}>"