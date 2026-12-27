from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.favorite import Favorite
from models.news import News


async def is_news_favorited(db: AsyncSession, user_id: int, news_id: int):
    """检查新闻是否已被用户收藏"""
    result = await db.execute(
        select(Favorite)
        .where(
            (Favorite.user_id == user_id) &
            (Favorite.news_id == news_id)
        )
    )
    return result.scalar_one_or_none() is not None

async def add_favorite(db: AsyncSession, user_id: int, news_id: int):
    """添加收藏"""
    favorite = Favorite(user_id=user_id, news_id=news_id)
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)
    return favorite

async def remove_favorite(db: AsyncSession, user_id: int, news_id: int):
    """取消收藏"""
    result = await db.execute(
        select(Favorite)
        .where(
            (Favorite.user_id == user_id) &
            (Favorite.news_id == news_id)
        )
    )
    favorite = result.scalar_one_or_none()
    if favorite:
        await db.delete(favorite)
        await db.commit()
        return True
    return False

async def get_favorite_list(
    db: AsyncSession,
    user_id: int,
    page: int = 1,
    page_size: int = 10,
):
    """获取用户收藏列表"""
    result = await db.execute(
        select(func.count(Favorite.id))
        .where(Favorite.user_id == user_id)
    )
    total = result.scalar_one()

    result = await db.execute(
        select(News, Favorite.created_at)
        .join(Favorite, News.id == Favorite.news_id)
        .where(Favorite.user_id == user_id)
        .order_by(Favorite.created_at.desc(), News.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    rows = result.all()
    return rows, total

async def clear_favorite_list(db: AsyncSession, user_id: int):
    """清空用户收藏列表"""
    result = await db.execute(
        select(Favorite)
        .where(Favorite.user_id == user_id)
    )
    favorites = result.scalars().all()
    total = 0
    for favorite in favorites:
        await db.delete(favorite)
        total += 1
    await db.commit()
    return total