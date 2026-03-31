"""
认证服务
"""
import sys
import os

# 添加项目根目录到路径
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
sys.path.insert(0, PROJECT_ROOT)

from typing import Optional, Tuple
from app.utils.password import hash_password, verify_password
from app.utils.jwt import create_token


class AuthService:
    def __init__(self, storage_service):
        self.storage = storage_service
    
    def register(self, username: str, password: str, role: str = "user") -> Tuple[bool, str, Optional[dict]]:
        """
        用户注册
        返回: (成功, 消息, 用户信息)
        """
        # 检查用户名是否存在
        existing = self.storage.get_user_by_username(username)
        if existing and existing.get("password_hash"):
            return False, "用户名已存在", None
        
        # 加密密码
        password_hash = hash_password(password)
        
        # 创建用户
        user_id = self.storage.create_user_with_password(username, password_hash, role)
        
        # 生成Token
        token = create_token(user_id, username, role)
        
        return True, "注册成功", {
            "user_id": user_id,
            "username": username,
            "role": role,
            "token": token,
        }
    
    def login(self, username: str, password: str) -> Tuple[bool, str, Optional[dict]]:
        """
        用户登录
        返回: (成功, 消息, 用户信息)
        """
        # 获取用户
        user = self.storage.get_user_by_username(username)
        if not user:
            return False, "用户不存在", None
        
        # 验证密码
        if not user.get("password_hash"):
            return False, "该用户未设置密码，请先注册", None
        
        if not verify_password(password, user["password_hash"]):
            return False, "密码错误", None
        
        # 生成Token
        role = user.get("role", "user")
        token = create_token(user["user_id"], username, role)
        
        return True, "登录成功", {
            "user_id": user["user_id"],
            "username": username,
            "role": role,
            "token": token,
        }
