from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from schemas.news import NewsBrief


class FavoriteCheckResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    is_favorite: bool = Field(..., alias="isFavorite", description="是否收藏")


class FavoriteAddRequest(BaseModel):
    news_id: int = Field(..., alias="newsId", description="新闻ID")


class FavoriteAddResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    id: int = Field(..., description="收藏ID")
    user_id: int = Field(..., alias="userId", description="用户ID")
    news_id: int = Field(..., alias="newsId", description="新闻ID")
    favorite_time: datetime = Field(..., alias="favoriteTime", description="收藏时间")


class FavoriteNewsItem(NewsBrief):
    # model_config（populate_by_name / from_attributes）由 NewsBrief 提供：
    # populate_by_name=True            允许用 alias 或字段名填充数据
    # from_attributes=True             允许直接从 ORM 对象的属性取值
    favorite_time: datetime = Field(..., alias="favoriteTime", description="收藏时间")


class FavoriteListResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[FavoriteNewsItem] = Field(..., alias="list", description="收藏列表")
    total: int = Field(..., description="总数量")
    has_more: bool = Field(..., alias="hasMore", description="是否有更多数据")
