import uuid
from datetime import datetime, timedelta

from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from cache.token_cache import delete_cache_token, get_cache_token, set_cache_token
from models.users import User, UserToken
from schemas.users import UserRegisterRequest, UserUpdateRequest
from utils import security

async def get_user_by_username(db: AsyncSession, username: str):
    """根据用户名获取用户信息"""
    result = await db.execute(
        select(User)
        .where(User.username == username)
    )
    # 查不到返回 None，查到返回 User 对象
    return result.scalar_one_or_none()


# 创建用户
async def create_user(db: AsyncSession,user_data: UserRegisterRequest):
    # 先做密码加密处理，数据库只保存哈希值，不保存明文
    hashed_password = security.get_hash_password(user_data.password)

    user=User(
        username=user_data.username,
        password=hashed_password,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)  # 刷新后 user.id、created_at 等由数据库生成的字段才可用
    return user

# 生成token
async def create_token(db:AsyncSession,user_id: int):
    # 生成token +设置过期时间；每个用户只保留一条 token 记录，重复登录时更新旧记录
    token = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(days=7)  # 设置过期时间为7天后
    result = await db.execute(
        select(UserToken)
        .where(UserToken.user_id == user_id)
    )
    user_token = result.scalar_one_or_none()
    if user_token:
        # 已存在旧 token：先删掉旧 token 对应的验证缓存，再覆盖为新 token
        # 否则旧 token 在缓存过期前仍然能通过验证
        await delete_cache_token(user_token.token)
        user_token.token = token
        user_token.expires_at = expires_at
    else:
        user_token = UserToken(
            user_id=user_id,
            token=token,
            expires_at=expires_at
        )
        db.add(user_token)
    await db.commit()
    await db.refresh(user_token)

    return user_token

async def authenticate_user(db: AsyncSession, username: str, password: str):
    """验证用户登录：用户名不存在或密码不匹配都返回 None"""
    user = await get_user_by_username(db, username)
    if not user:
        return None
    if not security.verify_password(password, user.password):
        return None
    return user

async def get_user_by_token(db: AsyncSession, token: str):
    """根据token获取用户信息"""
    # 第一步：先查 Redis 缓存（key 为 user_token:{token}，value 是 User 的字典）
    cache = await get_cache_token(token)
    if cache is not None:
        # 命中缓存：不用查 MySQL，直接用字典还原成 User 对象返回
        # 缓存由 jsonable_encoder(user) 写入，key 都是蛇形且和 User 属性名一致，所以可以 User(**cache) 这样构造
        return User(**cache)

    # 第二步：缓存未命中，查数据库 user_token 表
    result = await db.execute(
        select(UserToken)
        .where(UserToken.token == token)
    )
    db_token = result.scalar_one_or_none()
    # token 不存在或已过期，视为未登录；无效 token 不写缓存
    if not db_token or db_token.expires_at < datetime.now():
        return None

    # 第三步：token 有效，根据 user_id 查出用户
    result = await db.execute(
        select(User)
        .where(User.id == db_token.user_id)
    )
    user = result.scalar_one_or_none()
    if user is None:
        return None

    # 第四步：把用户信息写入缓存，下次同一个 token 请求直接命中缓存
    # 缓存过期时间不能超过 token 剩余有效时间：
    # 正常情况下 token 有 7 天，取默认的 2400 秒即可；
    # 但如果 token 快过期时（比如只剩 100 秒）才首次写入缓存，固定 2400 秒会让缓存比 token 活得更久，
    # 导致过期 token 仍能命中缓存通过校验，所以 TTL 取 min(2400, 剩余秒数)，至少为 1 秒
    remaining = int((db_token.expires_at - datetime.now()).total_seconds())
    expire = min(2400, max(remaining, 1))
    await set_cache_token(token, jsonable_encoder(user), expire)
    return user

async def update_user(db: AsyncSession, username: str, user_update: UserUpdateRequest):
    """更新用户信息"""
    result = await db.execute(
        update(User)
        .where(User.username == username)
        .values(
            **user_update.model_dump(
                exclude_unset=True,  # 只更新提供的字段
                exclude_none=True  # 排除值为 None 的字段
            )
        )
    )
    await db.commit()

    if result.rowcount == 0:
        raise HTTPException(status_code=404, detail="用户不存在")
    # 更新后重新查询，返回最新数据
    updated_user = await get_user_by_username(db, username)

    # 用户资料已变更，token 缓存里存的是旧资料，需要删除该用户所有 token 对应的缓存
    # 下次请求校验 token 时会重新查库并写入最新用户信息
    tokens = (await db.execute(
        select(UserToken.token).where(UserToken.user_id == updated_user.id)
    )).scalars().all()
    for t in tokens:
        await delete_cache_token(t)

    return updated_user

async def update_user_password(db: AsyncSession, user: User, old_password: str, new_password: str):
    """更新用户密码，并让该用户所有旧 token 失效"""
    # 旧密码校验失败或新旧密码相同，返回 False 表示修改失败
    if not security.verify_password(old_password, user.password):
        return False
    if old_password == new_password:
        return False
    # user 已由当前会话加载，直接改属性即可，提交时会自动 UPDATE
    user.password = security.get_hash_password(new_password)

    # 先查出该用户当前的 token，用于删除对应的缓存
    tokens = (await db.execute(
        select(UserToken.token).where(UserToken.user_id == user.id)
    )).scalars().all()

    # 改密后强制重新登录：删除该用户所有 token
    await db.execute(
        delete(UserToken)
        .where(UserToken.user_id == user.id)
    )
    await db.commit()
    await db.refresh(user)

    # 数据库中的 token 已删除，同时删除 Redis 里的 token 验证缓存
    # 否则旧 token 在缓存过期前还能通过 get_current_user 校验
    for t in tokens:
        await delete_cache_token(t)

    return True

