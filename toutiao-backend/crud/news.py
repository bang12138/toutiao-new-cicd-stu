from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from cache.news_cache import (
    get_cache_categories,
    get_cache_news_count,
    get_cache_news_detail,
    get_cache_news_list,
    get_cache_related_news,
    set_cache_categories,
    set_cache_news_count,
    set_cache_news_detail,
    set_cache_news_list,
    set_cache_related_news,
)
from models.news import Category, News

async def get_categories(db: AsyncSession,skip:int=0, limit:int=100):
    """获取所有新闻分类"""
    cache = await get_cache_categories()
    if cache is not None:
        return cache
    result = await db.execute(
        select(Category)
        .offset(skip)
        .limit(limit)
        .order_by(Category.sort_order)

    )
    categories = result.scalars().all()
    if categories:
        categories = jsonable_encoder(categories)
        await set_cache_categories(categories)
    return categories

async def get_news_list(db: AsyncSession, category_id: int, skip: int = 0, limit: int = 10):
    """获取新闻列表"""
    page = skip // limit + 1
    cache = await get_cache_news_list(category_id, page, limit)
    if cache is not None:
        return cache

    result = await db.execute(
        select(News)
        .where(News.category_id == category_id)
        .order_by(News.publish_time.desc(), News.id.desc())
        .offset(skip)
        .limit(limit)
    )
    news_list = result.scalars().all()
    news_data = jsonable_encoder(news_list)
    # jsonable_encoder是
    # 将SQLAlchemy模型对象转换为JSON可序列化的Python数据结构（如字典或列表）的工具。
    # 它会递归地处理模型对象及其嵌套关系，将其转换为基本的Python数据类型，
    # 以便可以轻松地进行JSON序列化和传输。
    if news_data:
        await set_cache_news_list(category_id, page, limit, news_data)
    return news_list


async def get_news_count(db: AsyncSession, category_id: int):
    """获取新闻总数"""
    cache = await get_cache_news_count(category_id)
    if cache is not None:
        return cache
    result = await db.execute(
        select(func.count(News.id))
        .where(News.category_id == category_id)
    )
    count = result.scalar()
    if count is not None:
        await set_cache_news_count(category_id, count)
    return count


async def get_news_detail(db: AsyncSession, news_id: int):
    """获取新闻详情"""
    cache = await get_cache_news_detail(news_id)
    if cache is not None:
        return News(**cache)

    result = await db.execute(
        select(News)
        .where(News.id == news_id)
    )
    news_detail = result.scalar_one_or_none()
    if news_detail:
        news_data = jsonable_encoder(news_detail)
        await set_cache_news_detail(news_id, news_data)
    return news_detail

async def increase_news_views(db: AsyncSession, news_id: int):
    """增加新闻浏览量"""
    result = await db.execute(
        update(News)
        .where(News.id == news_id)
        .values(views=News.views + 1)
    )
    await db.commit()
    return result.rowcount > 0

async def get_relatedNews(db: AsyncSession, news_id: int,limit: int = 5):
    """获取相关新闻"""
    cache = await get_cache_related_news(news_id, limit)
    if cache is not None:
        return [News(**item) for item in cache]
    # 首先获取当前新闻的分类ID（标量，不是 Result 对象）
    category_id = (
        await db.execute(select(News.category_id).where(News.id == news_id))
    ).scalar_one_or_none()
    if category_id is None:
        return []
    result = await db.execute(
        select(News)
        .where(
            News.category_id == category_id,
            News.id != news_id  # 排除当前新闻
        )
        .order_by(
            News.publish_time.desc(),
            News.views.desc()
                  )
        .limit(limit)
    )
    related_news = result.scalars().all()
    if related_news:
        news_data = jsonable_encoder(related_news)
        await set_cache_related_news(news_id, limit, news_data)
    return related_news
