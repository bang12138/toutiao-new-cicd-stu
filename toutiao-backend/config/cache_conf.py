import json
import os
from typing import Any

import redis.asyncio as redis
from dotenv import load_dotenv

# 加载项目根目录 .env 中的环境变量
load_dotenv()

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))
REDIS_DB = int(os.getenv("REDIS_DB", "0"))
# 没配密码时环境变量是空字符串或不存在，转为 None，redis-py 就不会发送 AUTH
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD") or None

# 创建 Redis 连接池
redis_client =redis.Redis(
    host=REDIS_HOST,        # Redis 服务器的主机名或 IP 地址
    port=REDIS_PORT,        # Redis 服务器的端口号
    db=REDIS_DB,            # Redis 数据库编号,0-15
    password=REDIS_PASSWORD,  # Redis 密码，无密码时为 None
    decode_responses=True   # 自动解码为字符串
)
#读取缓存
#字符串
async def get_cache(key: str):
    try:
        return await redis_client.get(key)
    except redis.RedisError as e:
        print(f"Redis error: {e}")
        return None
#列表或者字典
async def get_json_cache(key: str):
    try:
        data = await redis_client.get(key)
        if data:
            return json.loads(data)  # 将字符串转换为列表或字典
    except redis.RedisError as e:
        print(f"Redis error: {e}")
    return None
#设置缓存
async def set_cache(key: str, value:Any, expire: int = 3600):
    try:
        if isinstance(value, (dict, list)):
            value = json.dumps(value, ensure_ascii=False)  # 将列表或字典转换为字符串
                            # ensure_ascii=False是为了防止中文乱码问题
        await redis_client.setex(key, expire, value)
    except redis.RedisError as e:
        print(f"Redis error: {e}")
        return False
# 删除缓存
async def delete_cache(key: str) -> bool:
    try:
        return bool(await redis_client.delete(key))
    except redis.RedisError as e:
        print(f"Redis error: {e}")
        return False