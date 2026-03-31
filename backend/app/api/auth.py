"""
认证API路由
"""
from fastapi import APIRouter, HTTPException, status, Depends

from app.models.user import UserRegister, UserLogin, UserResponse, TokenResponse
from app.services.auth_service import AuthService
from app.dependencies import get_current_user

# 导入现有存储服务
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from core.storage_service import StorageService

router = APIRouter(prefix="/auth", tags=["认证"])

# 全局存储服务实例
_storage = None

def get_storage():
    global _storage
    if _storage is None:
        _storage = StorageService()
    return _storage


@router.post("/register", response_model=TokenResponse)
async def register(data: UserRegister):
    """用户注册"""
    if len(data.username) < 2:
        raise HTTPException(status_code=400, detail="用户名至少2个字符")
    if len(data.password) < 4:
        raise HTTPException(status_code=400, detail="密码至少4个字符")
    
    storage = get_storage()
    auth_service = AuthService(storage)
    
    success, message, user_data = auth_service.register(data.username, data.password)
    
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return TokenResponse(**user_data)


@router.post("/login", response_model=TokenResponse)
async def login(data: UserLogin):
    """用户登录"""
    storage = get_storage()
    auth_service = AuthService(storage)
    
    success, message, user_data = auth_service.login(data.username, data.password)
    
    if not success:
        raise HTTPException(status_code=401, detail=message)
    
    return TokenResponse(**user_data)


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """获取当前用户信息"""
    storage = get_storage()
    user = storage.get_user(current_user["user_id"])
    
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    return UserResponse(
        user_id=user.user_id,
        username=user.username,
        role=current_user.get("role", "user"),
        created_at=user.created_at,
    )
