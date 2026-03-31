"""
用户相关Pydantic模型
"""
from pydantic import BaseModel
from typing import Optional


class UserRegister(BaseModel):
    """用户注册请求"""
    username: str
    password: str


class UserLogin(BaseModel):
    """用户登录请求"""
    username: str
    password: str


class UserResponse(BaseModel):
    """用户信息响应"""
    user_id: int
    username: str
    role: str
    created_at: Optional[str] = None


class TokenResponse(BaseModel):
    """登录成功响应"""
    user_id: int
    username: str
    role: str
    token: str


class MessageResponse(BaseModel):
    """通用消息响应"""
    message: str
    success: bool = True
