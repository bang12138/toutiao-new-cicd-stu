from typing import Any

from config.cache_conf import delete_cache, get_json_cache, set_cache

# token 校验缓存的 key 前缀，完整 key 形如：user_token:{token字符串}
TOKEN_PREFIX = "user_token:"

async def get_cache_token(token: str):
    """读取 token 对应的缓存用户信息（dict）；未命中或异常返回 None"""
    return await get_json_cache(f"{TOKEN_PREFIX}{token}")

async def set_cache_token(token: str, user_data: dict[str, Any], expire: int = 2400):
    """写入 token -> 用户信息 的缓存
    user_data 由 jsonable_encoder(User) 得到，字段名与 User 属性一致，读取后可 User(**cache) 还原
    expire 默认 2400 秒，必须小于 token 本身 7 天的有效期，避免缓存比 token 活得更久
    """
    return await set_cache(f"{TOKEN_PREFIX}{token}", user_data, expire)

async def delete_cache_token(token: str):
    """删除 token 对应的缓存（登录覆盖旧 token、改密、注销等场景使用）"""
    return await delete_cache(f"{TOKEN_PREFIX}{token}")