from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class NewsBrief(BaseModel):
    """新闻简要信息，供收藏、浏览历史等列表复用"""

    model_config = ConfigDict(populate_by_name=True, from_attributes=True)

    id: int = Field(..., description="新闻ID")
    title: str = Field(..., description="新闻标题")
    description: str | None = Field(None, description="新闻简介")
    image: str | None = Field(None, description="封面图片URL")
    author: str | None = Field(None, description="作者")
    category_id: int = Field(..., alias="categoryId", description="分类ID")
    views: int = Field(..., description="浏览量")
    publish_time: datetime = Field(..., alias="publishTime", description="发布时间")