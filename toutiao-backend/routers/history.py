from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db
from crud import history
from models.users import User
from schemas.history import HistoryAddRequest, HistoryAddResponse, HistoryListResponse, HistoryItem
from utils import auth
from utils.response import success_response

router = APIRouter(prefix="/api/history", tags=["history"])


@router.post("/add")
async def add_history(
    history_add: HistoryAddRequest,
    user: User = Depends(auth.get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """添加或更新当前用户的新闻浏览记录"""
    record = await history.add_history(db, user.id, history_add.news_id)
    if record is None:
        raise HTTPException(status_code=404, detail="新闻不存在")

    return success_response(
        message="添加成功",
        data=HistoryAddResponse(
            id=record.id,
            user_id=record.user_id,
            news_id=record.news_id,
            view_time=record.view_time,
        ),
    )

@router.get("/list")
async def get_history_list(
        page: int = Query(1, ge=1, description="页码"),
        page_size: int = Query(10, alias="pageSize", le=100, gt=0, description="每页数量"),
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """获取当前用户的新闻浏览记录列表"""
    rows, total = await history.get_history_list(
        db,
        user.id,
        page=page,
        page_size=page_size
    )
    items = [
        HistoryItem(
            id=news.id,
            title=news.title,
            description=news.description,
            image=news.image,
            author=news.author,
            category_id=news.category_id,
            views=news.views,
            publish_time=news.publish_time,
            view_time=view_time,
        )
        for news, view_time in rows
    ]
    return success_response(
        message="获取浏览记录列表成功",
        data=HistoryListResponse(
            items=items,
            total=total,
            has_more=total > page * page_size
        )
    )
 # DELETE /api/history/delete/{history_id}
@router.delete("/delete/{history_id}")
async def delete_history(
        history_id: int,
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """删除当前用户的新闻浏览记录"""
    result = await history.delete_history(db, history_id, user.id)
    if not result:
        raise HTTPException(status_code=404, detail="浏览记录不存在")

    return success_response(
        message="删除浏览记录成功"
    )

# DELETE /api/history/clear
@router.delete("/clear")
async def clear_history(
        user: User = Depends(auth.get_current_user),
        db: AsyncSession = Depends(get_db)
):
    """清空当前用户的新闻浏览记录"""
    await history.clear_history_list(db, user.id)

    return success_response(
        message="清空浏览记录成功"
    )
