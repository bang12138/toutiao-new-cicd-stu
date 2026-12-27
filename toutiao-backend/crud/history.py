from datetime import datetime

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from models.history import History
from models.news import News


async def add_history(db: AsyncSession, user_id: int, news_id: int) -> History | None:
    """新增浏览历史，已有记录则更新时间。"""
    news_result = await db.execute(select(News.id).where(News.id == news_id))
    if news_result.scalar_one_or_none() is None:
        return None

    result = await db.execute(
        select(History).where(
            History.user_id == user_id,
            History.news_id == news_id,
        )
    )
    history = result.scalar_one_or_none()
    if history is None:
        history = History(user_id=user_id, news_id=news_id)
        db.add(history)
    else:
        history.view_time = datetime.now()

    await db.commit()
    await db.refresh(history)
    return history

async def get_history_list(
    db: AsyncSession,
    user_id: int,
    page: int = 1,
    page_size: int = 10,
):
    """获取用户浏览历史列表"""
    total_result = await db.execute(
        select(func.count(History.id)).where(History.user_id == user_id)
    )
    total = total_result.scalar_one()

    result = await db.execute(
        select(News, History.view_time)
        .join(History, History.news_id == News.id)
        .where(History.user_id == user_id)
        .order_by(History.view_time.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = result.all()
    return rows, total

async def delete_history(
        db: AsyncSession,
        history_id: int,
        user_id: int
) :
    """删除用户单挑浏览历史记录"""
    result = await db.execute(
        select(History).where(
            History.id == history_id,
            History.user_id == user_id
        )
    )
    history = result.scalar_one_or_none()
    if history is None:
        return False

    await db.delete(history)
    await db.commit()
    return True

async def clear_history_list(
        db: AsyncSession,
        user_id: int
):
    """清空用户浏览历史"""
    result = await db.execute(
        select(History).where(History.user_id == user_id)
    )
    history_list = result.scalars().all()
    for history in history_list:
        await db.delete(history)
    await db.commit()
    return True




