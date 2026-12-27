from datetime import datetime

from sqlalchemy import ForeignKey, Index, Integer, String, Text, text
from sqlalchemy.dialects.mysql import INTEGER, TIMESTAMP
from sqlalchemy.orm import Mapped, mapped_column

from models.base import Base, TimestampMixin


class Category(Base, TimestampMixin):
    """新闻分类表 news_category"""

    __tablename__ = "news_category"
    __table_args__ = (
        Index("name_UNIQUE", "name", unique=True),
        {"comment": "新闻分类表"},
    )

    id: Mapped[int] = mapped_column(INTEGER(unsigned=True), primary_key=True, autoincrement=True, comment="分类ID")
    name: Mapped[str] = mapped_column(String(50), nullable=False, comment="分类名称")
    sort_order: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default=text("0"), comment="排序顺序"
    )
    #  __repr__是一个特殊方法，用于定义对象的字符串表示形式。
    #  当你打印对象或在调试时查看对象时，
    #  Python会调用这个方法来获取对象的字符串表示。
    def __repr__(self) -> str:
        return f"<Category id={self.id} name={self.name} sort_order={self.sort_order}>"

class News(Base, TimestampMixin):
    """新闻表 news"""

    __tablename__ = "news"
    __table_args__ = (
        Index("fk_news_category_idx", "category_id"),
        Index("idx_publish_time", text("publish_time DESC")),
        {"comment": "新闻表"},
    )
    # 高频查询场景添加索引，降低查询时间
    id: Mapped[int] = mapped_column(INTEGER(unsigned=True), primary_key=True, autoincrement=True, comment="新闻ID")
    title: Mapped[str] = mapped_column(String(255), nullable=False, comment="新闻标题")
    description: Mapped[str | None] = mapped_column(String(500), comment="新闻简介")
    content: Mapped[str] = mapped_column(Text, nullable=False, comment="新闻内容")
    image: Mapped[str | None] = mapped_column(String(255), comment="封面图片URL")
    author: Mapped[str | None] = mapped_column(String(50), comment="作者")
    category_id: Mapped[int] = mapped_column(
        INTEGER(unsigned=True),
        ForeignKey("news_category.id", ondelete="RESTRICT", onupdate="CASCADE"),
        nullable=False,
        comment="分类ID",
    )
    views: Mapped[int] = mapped_column(
        INTEGER(unsigned=True), nullable=False, default=0, server_default=text("0"), comment="浏览量"
    )
    publish_time: Mapped[datetime] = mapped_column(
        TIMESTAMP, nullable=False, server_default=text("CURRENT_TIMESTAMP"), comment="发布时间"
    )

    def __repr__(self) -> str:
        return f"<News id={self.id} title={self.title!r}>"