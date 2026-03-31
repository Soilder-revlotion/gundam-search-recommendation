"""
创建/升级管理员账号
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.storage_service import StorageService
from backend.app.utils.password import hash_password

def create_admin(username: str, password: str):
    """创建或升级为管理员账号"""
    storage = StorageService()
    
    # 检查用户是否存在
    user = storage.get_user_by_username(username)
    
    if user:
        # 更新为管理员
        cursor = storage.conn.cursor()
        password_hash = hash_password(password)
        cursor.execute(
            "UPDATE users SET role = 'admin', password_hash = ? WHERE username = ?",
            (password_hash, username)
        )
        storage.conn.commit()
        print(f"✓ 用户 '{username}' 已升级为管理员")
    else:
        # 创建新管理员
        password_hash = hash_password(password)
        storage.create_user_with_password(username, password_hash, role="admin")
        print(f"✓ 管理员账号 '{username}' 创建成功")
    
    print(f"\n管理员账号信息：")
    print(f"  用户名: {username}")
    print(f"  密码: {password}")
    print(f"  角色: admin")

if __name__ == "__main__":
    # 默认管理员账号
    admin_username = "admin"
    admin_password = "admin123"
    
    # 可以从命令行参数获取
    if len(sys.argv) >= 3:
        admin_username = sys.argv[1]
        admin_password = sys.argv[2]
    
    create_admin(admin_username, admin_password)
