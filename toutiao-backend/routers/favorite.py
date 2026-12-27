from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from crud import favorite
from config.db_conf import get_db
from models.users import User
from schemas.favorite import (
    FavoriteAddRequest,
    FavoriteAddResponse,
    FavoriteCheckResponse,
    FavoriteListResponse,
    FavoriteNewsItem,
)
from utils import auth
from utils.response import success_response

router = APIRouter(prefix="/api/favorite", tags=["favorite"])

@router.get("/check")
async def check_favorite(
        news_id: int=Query(..., alias="newsId", description="新闻ID"),
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """检查用户是否收藏了某条新闻"""
    is_favorite = await favorite.is_news_favorited(db, user.id, news_id)
    return success_response(
        message="检查收藏状态成功",
        data=FavoriteCheckResponse(is_favorite=is_favorite)
    )
@router.post("/add")
async def add_favorite(
        favorite_add: FavoriteAddRequest,
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """添加收藏"""
    # 检查是否已经收藏过
    if await favorite.is_news_favorited(db, user.id, favorite_add.news_id):
        raise HTTPException(status_code=400, detail="新闻已收藏")

    # 添加收藏
    new_favorite = await favorite.add_favorite(db, user.id, favorite_add.news_id)
    return success_response(
        message="添加收藏成功",
            data=FavoriteAddResponse(
                id=new_favorite.id,
                user_id=new_favorite.user_id,
                news_id=new_favorite.news_id,
                favorite_time=new_favorite.created_at,
            )
    )

@router.delete("/remove")
async def remove_favorite(
        news_id: int = Query(..., alias="newsId", description="新闻ID"),
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """取消收藏"""
    # 检查是否已经收藏过
    if not await favorite.is_news_favorited(db, user.id, news_id):
        raise HTTPException(status_code=400, detail="收藏记录不存在")

    # 删除收藏
    result = await favorite.remove_favorite(db, user.id, news_id)
    if not result:
        raise HTTPException(status_code=500, detail="取消收藏失败")

    return success_response(
        message="取消收藏成功"
    )
@router.get("/list")
async def get_favorite_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, alias="pageSize", le=100, gt=0, description="每页数量"),
    user: User = Depends(auth.get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取当前用户的收藏新闻列表"""
    rows, total = await favorite.get_favorite_list(
        db,
        user.id,
        page=page,
        page_size=page_size,
    )

    items = [
        FavoriteNewsItem(
            id=news.id,
            title=news.title,
            description=news.description,
            image=news.image,
            author=news.author,
            category_id=news.category_id,
            views=news.views,
            publish_time=news.publish_time,
            favorite_time=favorite_time,
        )
        for news, favorite_time in rows
    ]

    return success_response(
        message="success",
        data=FavoriteListResponse(
            items=items,
            total=total,
            has_more=total > page * page_size,
        ),
    )
@router.delete("/clear")
async def clear_favorite_list(
        db: AsyncSession = Depends(get_db),
        user: User = Depends(auth.get_current_user)
):
    # 清空收藏列表
    total = await favorite.clear_favorite_list(db, user.id)
    return success_response(
        message=f"成功删除{total}条收藏记录"
    )