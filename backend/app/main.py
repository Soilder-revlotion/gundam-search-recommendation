"""
高达模型搜索推荐系统 - FastAPI后端入口
"""
import sys
import os

# 添加项目根目录到路径
BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJECT_ROOT = os.path.dirname(BACKEND_DIR)
sys.path.insert(0, PROJECT_ROOT)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import CORS_ORIGINS, STATIC_DIR, API_HOST, API_PORT
from app.api import auth, search, products, recommendations, logs, email

# 创建FastAPI应用
app = FastAPI(
    title="高达模型搜索推荐系统API",
    description="支持闲鱼/淘宝搜索分析 + 协同过滤推荐",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务（截图）
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static/screenshots", StaticFiles(directory=STATIC_DIR), name="screenshots")

# 产品图片静态文件服务
PRODUCT_IMAGES_DIR = os.path.join(PROJECT_ROOT, "product_images")
os.makedirs(PRODUCT_IMAGES_DIR, exist_ok=True)
app.mount("/static/product_images", StaticFiles(directory=PRODUCT_IMAGES_DIR), name="product_images")

# 注册路由
app.include_router(auth.router, prefix="/api")
app.include_router(search.router, prefix="/api")
app.include_router(products.router, prefix="/api")
app.include_router(recommendations.router, prefix="/api")
app.include_router(logs.router, prefix="/api")
app.include_router(email.router, prefix="/api")


@app.get("/")
async def root():
    """API根路径"""
    return {
        "message": "高达模型搜索推荐系统API",
        "docs": "/docs",
        "version": "1.0.0",
    }


@app.get("/api/health")
async def health_check():
    """健康检查"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=API_HOST, port=API_PORT)
