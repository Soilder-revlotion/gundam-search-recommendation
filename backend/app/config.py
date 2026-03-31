"""
后端API配置
"""
import os
import sys

# 添加父目录到路径，以便导入现有模块
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
sys.path.insert(0, PROJECT_ROOT)

# API服务配置
API_HOST = "0.0.0.0"
API_PORT = 8000

# JWT配置
JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "gundam-search-secret-key-2024")
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60 * 24 * 7  # 7天

# CORS配置
CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

# 静态文件配置
STATIC_DIR = os.path.join(PROJECT_ROOT, "data", "screenshots")
