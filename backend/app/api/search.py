"""
搜索API路由
"""
import uuid
import asyncio
from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from typing import Optional

from app.models.search import (
    SearchRequest, SearchTaskResponse, SearchHistoryItem,
    SearchHistoryResponse, KeywordsResponse
)
from app.dependencies import get_current_user

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from core.storage_service import StorageService

router = APIRouter(prefix="/search", tags=["搜索"])

_storage = None

def get_storage():
    global _storage
    if _storage is None:
        _storage = StorageService()
    return _storage


# 全局日志队列（简单实现，生产环境应使用Redis）
search_logs = {}


def add_log(task_id: str, message: str):
    """添加日志"""
    if task_id not in search_logs:
        search_logs[task_id] = []
    search_logs[task_id].append(message)


async def send_email_notification(storage, user_id: int, task_id: str, keyword: str, platform: str, recommended_count: int):
    """搜索完成后发送邮件通知"""
    try:
        # 检查用户是否启用了邮件推送
        email_settings = storage.get_user_email_settings(user_id)
        if not email_settings.get("email_enabled") or not email_settings.get("email"):
            add_log(task_id, f"[INFO] 用户未启用邮件推送")
            return
        
        to_email = email_settings["email"]
        add_log(task_id, f"[INFO] 准备发送邮件通知到: {to_email}")
        
        # 获取推荐商品列表
        products = storage.get_task_recommended_products(task_id)
        if not products:
            add_log(task_id, f"[WARN] 未找到推荐商品，跳过邮件发送")
            return
        
        product_urls = [p["url"] for p in products]
        
        # 保存推送记录
        notification_id = storage.save_email_notification(
            user_id=user_id,
            task_id=task_id,
            keyword=keyword,
            platform=platform,
            recommended_count=recommended_count,
            product_urls=product_urls,
            email_to=to_email,
            status="pending"
        )
        
        # 发送邮件
        from app.services.email_service import EmailService
        email_service = EmailService(storage)
        success, message = email_service.send_recommendation_email(
            to_email=to_email,
            keyword=keyword,
            platform=platform,
            products=products,
            task_id=task_id
        )
        
        # 更新推送状态
        if success:
            storage.update_notification_status(notification_id, "sent")
            add_log(task_id, f"[OK] 邮件已发送到: {to_email}")
        else:
            storage.update_notification_status(notification_id, "failed", message)
            add_log(task_id, f"[ERROR] 邮件发送失败: {message}")
    
    except Exception as e:
        add_log(task_id, f"[ERROR] 邮件通知异常: {str(e)}")


async def run_search_task(task_id: str, user_id: int, keyword: str, platform: str):
    """后台执行搜索任务"""
    storage = get_storage()
    
    try:
        add_log(task_id, f"[INFO] 开始搜索任务: {keyword} ({platform})")
        storage.update_search_task(task_id, status="running")
        
        # 导入搜索相关模块
        from platforms.xianyu_platform import XianyuPlatform
        from platforms.taobao_platform import TaobaoPlatform
        from core.ai_service import AIService
        from core.browser_service import BrowserService
        from recommendation.recommendation_service import RecommendationService
        from models.data_models import Product
        from config import MAX_PRODUCTS, SCREENSHOTS_DIR
        from playwright.sync_api import sync_playwright
        import random
        import time
        
        # 选择平台
        if platform == "xianyu":
            plat = XianyuPlatform()
        else:
            plat = TaobaoPlatform()
        
        add_log(task_id, f"[INFO] 初始化AI服务...")
        ai_service = AIService()
        rec_service = RecommendationService(ai_service, storage)
        
        # 记录搜索历史
        storage.save_search_record(user_id, keyword, platform)
        
        add_log(task_id, f"[INFO] 启动浏览器...")
        
        # 在线程中运行同步的Playwright代码
        def run_playwright():
            stats = {"total": 0, "recommended": 0, "not_recommended": 0, "failed": 0}
            
            with sync_playwright() as p:
                browser_service = BrowserService()
                page = browser_service.initialize(p, platform)
                
                url = plat.get_home_url()
                add_log(task_id, f"[INFO] 访问: {url}")
                page.goto(url, wait_until="domcontentloaded", timeout=30000)
                time.sleep(random.uniform(2, 4))
                
                # 检查登录
                if not plat.check_login_status(page):
                    add_log(task_id, "[WARN] 需要登录，请在浏览器中手动登录（等待120秒）")
                    storage.update_search_task(task_id, status="need_login")
                    
                    # 轮询等待用户手动登录
                    LOGIN_WAIT_TIMEOUT = 120
                    LOGIN_POLL_INTERVAL = 5
                    waited = 0
                    logged_in = False
                    
                    while waited < LOGIN_WAIT_TIMEOUT:
                        time.sleep(LOGIN_POLL_INTERVAL)
                        waited += LOGIN_POLL_INTERVAL
                        add_log(task_id, f"[WARN] 等待登录中... ({waited}/{LOGIN_WAIT_TIMEOUT}秒)")
                        if plat.check_login_status(page):
                            logged_in = True
                            break
                    
                    if not logged_in:
                        add_log(task_id, "[ERROR] 等待登录超时(120秒)，请先登录后再搜索")
                        browser_service.close()
                        return stats
                    
                    # 登录成功
                    add_log(task_id, "[OK] 登录成功！保存登录状态...")
                    browser_service.save_auth_state(platform)
                    storage.update_search_task(task_id, status="running")
                
                add_log(task_id, f"[INFO] 已登录，开始搜索: {keyword}")
                plat.search_keyword(page, keyword)
                
                product_items = plat.collect_product_urls(page, MAX_PRODUCTS)
                total = len(product_items)
                storage.update_search_task(task_id, total_products=total)
                add_log(task_id, f"[INFO] 找到 {total} 个商品")
                
                if not product_items:
                    storage.update_search_task(task_id, status="completed", progress=100)
                    browser_service.close()
                    return stats
                
                prompt = plat.get_analysis_prompt()
                
                for i, item in enumerate(product_items):
                    product_url = item["url"]
                    search_price = item.get("price", 0.0)
                    stats["total"] += 1
                    progress = int((i + 1) / total * 100)
                    storage.update_search_task(task_id, progress=progress, analyzed_count=i+1)
                    
                    add_log(task_id, f"[INFO] [{i+1}/{total}] 分析商品...")
                    
                    screenshot_path, title, detail_price = plat.visit_and_screenshot(page, product_url, i + 1)
                    
                    # 优先使用搜索页价格，详情页价格作为备用
                    price = search_price if search_price > 0 else detail_price
                    
                    if not screenshot_path:
                        stats["failed"] += 1
                        add_log(task_id, f"[ERROR] [{i+1}/{total}] 访问失败")
                        continue
                    
                    result = ai_service.analyze_product(screenshot_path, prompt)
                    is_recommended, reason = ai_service.parse_analysis_result(result)
                    
                    # 保存图片到 product_images 目录，使用产品URL哈希命名
                    import hashlib
                    import shutil
                    product_images_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))), "product_images")
                    os.makedirs(product_images_dir, exist_ok=True)
                    
                    # 使用URL的hash作为文件名
                    url_hash = hashlib.md5(product_url.encode()).hexdigest()[:12]
                    saved_image_name = f"{url_hash}.png"
                    saved_image_path = os.path.join(product_images_dir, saved_image_name)
                    
                    try:
                        shutil.copy(screenshot_path, saved_image_path)
                        relative_image_path = f"/static/product_images/{saved_image_name}"
                    except Exception as e:
                        add_log(task_id, f"[WARN] 保存图片失败: {e}")
                        relative_image_path = ""
                    
                    product = Product(
                        url=product_url,
                        platform=platform,
                        title=title,
                        price=price,
                    )
                    product_id = storage.save_product(product, relative_image_path)
                    storage.save_recommendation(user_id, product_id, is_recommended, reason, task_id)
                    
                    if is_recommended:
                        stats["recommended"] += 1
                        add_log(task_id, f"[OK] [{i+1}/{total}] 推荐 - {reason}")
                        rec_service.process_new_product(product_id, title, screenshot_path, keyword)
                    else:
                        stats["not_recommended"] += 1
                        add_log(task_id, f"[SKIP] [{i+1}/{total}] 不推荐 - {reason}")
                        # 不推荐的商品也打标签（推荐算法需要），但跳过评分（省API费用）
                        rec_service.tagging_engine.generate_and_save_tags(product_id, title, keyword)
                    
                    # 删除临时截图
                    try:
                        os.remove(screenshot_path)
                    except:
                        pass
                
                browser_service.close()
            
            return stats
        
        # 在线程池中执行
        loop = asyncio.get_event_loop()
        stats = await loop.run_in_executor(None, run_playwright)
        
        storage.update_search_task(
            task_id,
            status="completed",
            progress=100,
            recommended_count=stats["recommended"]
        )
        add_log(task_id, f"[DONE] 搜索完成: 推荐{stats['recommended']}个, 不推荐{stats['not_recommended']}个")
        
        # 搜索完成后发送邮件通知
        if stats["recommended"] > 0:
            await send_email_notification(storage, user_id, task_id, keyword, platform, stats["recommended"])
        
    except Exception as e:
        add_log(task_id, f"[ERROR] 搜索失败: {str(e)}")
        storage.update_search_task(task_id, status="failed")


@router.post("/start", response_model=SearchTaskResponse)
async def start_search(
    data: SearchRequest,
    background_tasks: BackgroundTasks,
    current_user: dict = Depends(get_current_user)
):
    """启动搜索任务"""
    if not data.keyword.strip():
        raise HTTPException(status_code=400, detail="关键词不能为空")
    
    if data.platform not in ["xianyu", "taobao"]:
        raise HTTPException(status_code=400, detail="平台必须是 xianyu 或 taobao")
    
    storage = get_storage()
    task_id = str(uuid.uuid4())[:8]
    
    storage.create_search_task(task_id, current_user["user_id"], data.keyword, data.platform)
    
    # 后台执行搜索
    background_tasks.add_task(
        run_search_task,
        task_id,
        current_user["user_id"],
        data.keyword,
        data.platform
    )
    
    return SearchTaskResponse(
        task_id=task_id,
        status="pending",
        keyword=data.keyword,
        platform=data.platform,
    )


@router.get("/status/{task_id}", response_model=SearchTaskResponse)
async def get_task_status(task_id: str, current_user: dict = Depends(get_current_user)):
    """获取任务状态"""
    storage = get_storage()
    task = storage.get_search_task(task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="无权查看此任务")
    
    return SearchTaskResponse(**task)


@router.get("/logs/{task_id}")
async def get_task_logs(task_id: str, current_user: dict = Depends(get_current_user)):
    """获取任务日志"""
    storage = get_storage()
    task = storage.get_search_task(task_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    
    if task["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=403, detail="无权查看此任务")
    
    logs = search_logs.get(task_id, [])
    return {"logs": logs}


@router.get("/history", response_model=SearchHistoryResponse)
async def get_search_history(current_user: dict = Depends(get_current_user)):
    """获取搜索历史"""
    storage = get_storage()
    history = storage.get_user_search_history(current_user["user_id"], limit=50)
    
    return SearchHistoryResponse(
        history=[
            SearchHistoryItem(
                keyword=record.keyword,
                platform=record.platform,
                searched_at=record.searched_at,
            )
            for record in history
        ]
    )


@router.get("/keywords", response_model=KeywordsResponse)
async def get_keywords(current_user: dict = Depends(get_current_user)):
    """获取历史搜索关键词（去重）"""
    storage = get_storage()
    keywords = storage.get_user_search_keywords(current_user["user_id"])
    return KeywordsResponse(keywords=keywords)
