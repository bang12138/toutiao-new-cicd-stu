from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class UserRegisterRequest(BaseModel):
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")

class UserInfoBase(BaseModel):
 """
 ⽤户信息基础数据模型
 """
 nickname: Optional[str] = Field(None, max_length=50, description="昵称")
 avatar: Optional[str] = Field(None, max_length=255, description="头像URL")
 gender: Optional[str] = Field(None, max_length=10, description="性别")
 bio: Optional[str] = Field(None, max_length=500, description="个⼈简介")



class userInfoResponse(UserInfoBase):
    id :int
    username :str

    # 模型配置
    model_config = ConfigDict(

        from_attributes=True    # 允许从 ORM 对象中取值
    )


class UserAuthResponse(BaseModel):
    token :str
    user_info: userInfoResponse =Field(..., alias="userInfo", description="用户信息")

    # 模型配置
    model_config = ConfigDict(
        populate_by_name=True,  #alias字段可以通过别名填充，例如 user_info字段可以通过userInfo别名填充后面传入的userInfo字段会被映射到user_info字段
        from_attributes=True    # 允许从 ORM 对象中取值
    )

class UserUpdateRequest(BaseModel):
    nickname:str | None = Field(None, max_length=50, description="昵称")
    avatar:str | None = Field(None, max_length=255, description="头像URL")
    gender:str | None = Field(None, max_length=10, description="性别")
    bio:str | None = Field(None, max_length=500, description="个人简介")
    phone:str | None = Field(None, max_length=20, description="手机号")

class UserChangePasswordRequest(BaseModel):
    old_password: str = Field(..., alias="oldPassword", description="旧密码")
    new_password: str = Field(..., min_length=6, max_length=72, alias="newPassword", description="新密码")