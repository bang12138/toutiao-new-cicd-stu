from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

from crud import users
from models.users import User
from schemas.users import UserRegisterRequest, UserAuthResponse, userInfoResponse, UserUpdateRequest, \
    UserChangePasswordRequest
from config.db_conf import get_db
from utils import auth
from utils.response import success_response

router = APIRouter(prefix="/api/user", tags=["users"])

@router.post("/register")
async def register(
        user_data: UserRegisterRequest,
        db: AsyncSession = Depends(get_db),
):
    """用户注册"""
    if (await users.get_user_by_username(db, user_data.username)):
        raise HTTPException(status_code=400, detail="用户已存在")

    user =await users.create_user(db, user_data)
    token = await users.create_token(db, user.id)

    return success_response(
        message="注册成功",
        data=UserAuthResponse(
            token=token.token,
            userInfo=userInfoResponse.model_validate(user)
            # model_validate方法用于将ORM对象转换为Pydantic模型实例
        )
    )
@router.post("/login")
async def login(
        user_data: UserRegisterRequest,
        db: AsyncSession = Depends(get_db),
):
    """用户登录"""
    user = await users.authenticate_user(db, user_data.username, user_data.password)

    if not user:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    token = await users.create_token(db, user.id)
    return success_response(
        message="登录成功",
        data=UserAuthResponse(
            token=token.token,
            userInfo=userInfoResponse.model_validate(user)
        )
    )
@router.get("/info")
async def get_user_info(
        user: User = Depends(auth.get_current_user)
):
    """获取用户信息"""
    return success_response(
        message="获取用户信息成功",
        data=userInfoResponse.model_validate(user)
    )
@router.put("/update")
async def update_user_info(
        user_update: UserUpdateRequest,
        db: AsyncSession = Depends(get_db),
        user: User = Depends(auth.get_current_user)
):
    """更新用户信息"""
    user = await users.update_user(db, user.username, user_update)
    return success_response(
        message="更新用户信息成功",
        data=userInfoResponse.model_validate(user)
    )
@router.put("/password")
async def update_user_password(
        password_data: UserChangePasswordRequest,
        db: AsyncSession = Depends(get_db),
        user: User = Depends(auth.get_current_user)
):
    """更新用户密码"""
    if not await users.update_user_password(
        db,
        user,
        password_data.old_password,
        password_data.new_password,
    ):
        raise HTTPException(status_code=400, detail="旧密码错误或新密码与旧密码相同")
    return success_response(message="密码修改成功，请重新登录")


