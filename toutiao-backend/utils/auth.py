from fastapi import Header, Depends, HTTPException
from sqlalchemy.ext.asyncio.session import AsyncSession

from config.db_conf import get_db
from crud import users

async def get_current_user(
        authorization: str =Header(...,alias="Authorization"),
        # Header 读取请求头中的 Authorization 字段，格式为 "Bearer <token>"
        db: AsyncSession = Depends(get_db)
):
    # 从 "Bearer <token>" 中取出最后一段，得到实际 token 值
    token =authorization.split(" ")[-1]
    # 根据 token 查询对应 user_token 记录并校验是否过期，再查出所属用户
    user = await users.get_user_by_token(db, token)
    if not user:
        # token 不存在、已过期或对应用户不存在，返回 401 未认证
        raise HTTPException(status_code=401, detail="无效的token")

    # 验证成功，将用户对象注入需要登录的路由参数
    return user