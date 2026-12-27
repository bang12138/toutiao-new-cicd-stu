from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db
from crud import news as news_crud

# prefix: 所有路由的前缀为 /api/news
# tags: 路由的标签为 ["news"]
router = APIRouter(prefix="/api/news", tags=["news"])


@router.get("/categories")
async def get_categories(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    """获取新闻分类列表"""
    categories = await news_crud.get_categories(db, skip=skip, limit=limit)
    return {
        "code": 200,
        "message": "success",
        "data": categories
    }

@router.get("/list")
async def get_news_list(
    categoryId: int = Query(...),
    page: int = 1,
    pagesize: int = Query(10, le=100, gt=0),  # le 是最大值，gt 是最小值
    db: AsyncSession = Depends(get_db),
):
    """获取新闻列表"""
    skip = (page - 1) * pagesize
    news_list = await news_crud.get_news_list(db, category_id=categoryId, skip=skip, limit=pagesize)
    total = await news_crud.get_news_count(db, category_id=categoryId)
    hasmore :bool = total > page * pagesize
    return{
  "code": 200,
  "message": "success",
  "data": {
    "list": news_list,
      # 总量
    "total": total,
      # 是否还有更多
    "hasMore": hasmore
  }
}

@router.get("/detail")
async def get_news_detail(
        news_id: int = Query(..., alias="id", description="新闻ID"),
    db: AsyncSession = Depends(get_db),
):
    """获取新闻详情"""
    # 获取新闻详情
    detail = await news_crud.get_news_detail(db, news_id=news_id)

    # 根据新闻ID获取新闻详情，如果新闻不存在，抛出404异常
    if detail is None:
        raise HTTPException(status_code=404, detail="新闻不存在")

    # 增加浏览量
    views_res = await news_crud.increase_news_views(db, news_id=news_id)
    if not views_res:
        raise HTTPException(status_code=404, detail="增加浏览量失败")

    # 查询相关新闻
    related_news = await news_crud.get_relatedNews(db, news_id=news_id)

    return {
        "code": 200,
        "message": "success",
        "data": {
            #   id
            "id": detail.id,
            #   标题
            "title": detail.title,
            #   内容
            "content": detail.content,
            #   图片
            "image": detail.image,
            #   作者
            "author": detail.author,
            #   发布时间
            "publishTime": detail.publish_time,
            #  分类ID
            "categoryId": detail.category_id,
            #   浏览量
            "views": detail.views,
            #   相关新闻
            "relatedNews": [
                {
                    "id": n.id,
                    "title": n.title,
                    "content": n.content,
                    "author": n.author,
                    "categoryId": n.category_id,
                    "image": n.image,
                    "views": n.views,
                    "publishTime": n.publish_time,
                }
                for n in related_news
            ]
        }
    }


