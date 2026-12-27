#新闻分类
#Key --Value
from typing import Any

from config.cache_conf import get_json_cache, set_cache

CATEGORIES_KEY = "news:categories"
NEWS_LIST_PREFIX = "news_list:"
#获取新闻分类缓存
async def get_cache_categories():
    return await get_json_cache(CATEGORIES_KEY)

#写入新闻分类缓存
async def set_cache_categories(data:list[dict[str,Any]],expire:int=7200):
    return await set_cache(CATEGORIES_KEY,data,expire)

# 写入缓存 新闻列表
async def set_cache_news_list(category_id:int,page:int,size:int,news_list:list[dict[str,Any]],expire:int=1800):
    category_part = category_id if category_id is not None else "all"
    key = f"{NEWS_LIST_PREFIX}{category_part}:{page}:{size}"
    return await set_cache(key, news_list, expire)

# 读取缓存 新闻列表
async def get_cache_news_list(category_id:int,page:int,size:int):
    category_part = category_id if category_id is not None else "all"
    key = f"{NEWS_LIST_PREFIX}{category_part}:{page}:{size}"
    return await get_json_cache(key)

# 写入缓存 新闻详情
async def set_cache_news_detail(news_id:int,news_detail:dict[str,Any],expire:int=1800):
    key = f"news_detail:{news_id}"
    return await set_cache(key, news_detail, expire)

# 读取缓存 新闻详情
async def get_cache_news_detail(news_id:int):
    key = f"news_detail:{news_id}"
    return await get_json_cache(key)

#  写入缓存 新闻总数
async def set_cache_news_count(category_id:int,count:int,expire:int=3600):
    category_part = category_id if category_id is not None else "all"
    key = f"news_count:{category_part}"
    return await set_cache(key, count, expire)

# 读取缓存 新闻总数
async def get_cache_news_count(category_id:int):
    category_part = category_id if category_id is not None else "all"
    key = f"news_count:{category_part}"
    return await get_json_cache(key)

# 写入缓存 获取相关新闻
async def set_cache_related_news(news_id:int,limit:int,news_list:list[dict[str,Any]],expire:int=1800):
    key = f"news_related:{news_id}:{limit}"
    return await set_cache(key, news_list, expire)

# 读取缓存 获取相关新闻
async def get_cache_related_news(news_id:int,limit:int):
    key = f"news_related:{news_id}:{limit}"
    return await get_json_cache(key)



