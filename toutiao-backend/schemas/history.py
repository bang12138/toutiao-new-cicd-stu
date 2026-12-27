from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from schemas.news import NewsBrief


class HistoryAddRequest(BaseModel):
    news_id: int = Field(..., alias="newsId", gt=0, description="新闻ID")


class HistoryAddResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True,from_attributes=True)

    id: int
    user_id: int = Field(..., alias="userId", description="用户ID")
    news_id: int = Field(..., alias="newsId", description="新闻ID")
    view_time: datetime = Field(..., alias="viewTime", description="浏览时间")

class HistoryItem(NewsBrief):
    """浏览历史列表项：新闻信息 + 最近浏览时间"""

    view_time: datetime = Field(..., alias="viewTime", description="浏览时间")


class HistoryListResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    items: list[HistoryItem] = Field(..., alias="list", description="浏览历史列表")
    total: int = Field(..., description="总数量")
    has_more: bool = Field(..., alias="hasMore", description="是否有更多数据")

