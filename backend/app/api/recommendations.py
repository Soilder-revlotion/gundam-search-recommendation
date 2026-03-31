"""
推荐API路由
"""
import asyncio
from fastapi import APIRouter, HTTPException, Depends, Query, BackgroundTasks
from typing import Optional

from app.models.recommendation import RecommendationItem, RecommendationResponse, DataStatusResponse
from app.models.product import ProductResponse
from app.dependencies import get_current_user

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from core.storage_service import StorageService
from core.ai_service import AIService
from recommendation.recommendation_service import RecommendationService

router = APIRouter(prefix="/recommendations", tags=["推荐"])

_storage = None
_rec_service = None

def get_storage():
    global _storage
    if _storage is None:
        _storage = StorageService()
    return _storage

def get_rec_service():
    global _rec_service, _storage
    if _rec_service is None:
        storage = get_storage()
        ai_service = AIService()
        _rec_service = RecommendationService(ai_service, storage)
    return _rec_service


@router.get("", response_model=RecommendationResponse)
async def get_recommendations(
    strategy: str = Query("hybrid", pattern="^(tags|search|series|hybrid)$"),
    current_user: dict = Depends(get_current_user)
):
    """获取推荐商品"""
    rec_service = get_rec_service()
    
    results = rec_service.get_recommendations(current_user["user_id"], strategy)
    
    recommendations = []
    for r in results:
        p = r.product
        recommendations.append(RecommendationItem(
            product=ProductResponse(
                product_id=p.product_id,
                url=p.url,
                platform=p.platform,
                title=p.title or "",
                price=p.price or 0,
                tags_series=p.tags_series or "",
                tags_model=p.tags_model or "",
                tags_type=p.tags_type or "",
                tags_grade=p.tags_grade or "",
                appearance_score=p.appearance_score or 0,
                quality_score=p.quality_score or 0,
                image_path=getattr(p, 'image_path', '') or "",
                created_at=p.created_at,
            ),
            score=r.score,
            strategy=r.strategy,
            explanation=r.explanation,
        ))
    
    # 结果为空时返回策略专属的解释原因
    empty_reason = None
    if not recommendations:
        empty_reasons = {
            "tags": "您的推荐商品尚未匹配到同系列/同作品的其他商品，请继续搜索积累数据",
            "search": "当前没有其他用户搜索过相同的关键词，搜索关联推荐需要多用户数据积累",
            "series": "数据库中暂无同机体的其他等级版本（如您有RG，需要有HG/MG/PG版本才能推荐）",
            "hybrid": "数据积累不足，请继续搜索积累更多商品数据",
        }
        empty_reason = empty_reasons.get(strategy, "暂无推荐结果")
    
    return RecommendationResponse(
        recommendations=recommendations,
        total=len(recommendations),
        empty_reason=empty_reason,
    )


@router.get("/status", response_model=DataStatusResponse)
async def get_data_status(current_user: dict = Depends(get_current_user)):
    """获取数据积累状态"""
    rec_service = get_rec_service()
    
    status = rec_service.collaborative_filter.get_data_status(current_user["user_id"])
    
    return DataStatusResponse(**status)


@router.post("/retag")
async def retag_products(
    background_tasks: BackgroundTasks,
    current_user: dict = Depends(get_current_user)
):
    """为数据库中无标签的商品补打标签"""
    storage = get_storage()
    untagged = storage.get_untagged_products()

    if not untagged:
        return {"message": "所有商品已有标签", "count": 0}

    count = len(untagged)

    def run_retag():
        rec_service = get_rec_service()
        tagged = 0
        for product in untagged:
            try:
                # 通过推荐记录关联搜索关键词，给AI更多上下文
                keyword = storage.get_product_keyword(product.product_id)
                # 如果标题是无意义的页面标题，用关键词替代
                title = product.title
                if not title or title in ("为你推荐", "闲鱼", ""):
                    title = keyword
                tags = rec_service.tagging_engine.generate_and_save_tags(
                    product.product_id, title, keyword
                )
                if tags and any(v and v != "未知" for v in tags.values()):
                    tagged += 1
            except Exception:
                continue
        return tagged

    async def async_retag():
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, run_retag)

    background_tasks.add_task(async_retag)

    return {"message": f"已启动后台补标签任务", "count": count}
