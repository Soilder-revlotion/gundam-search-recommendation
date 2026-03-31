"""
商品API路由
"""
from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Optional

from app.models.product import ProductResponse, ProductListResponse
from app.dependencies import get_current_user

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
from core.storage_service import StorageService

router = APIRouter(prefix="/products", tags=["商品"])

_storage = None

def get_storage():
    global _storage
    if _storage is None:
        _storage = StorageService()
    return _storage


@router.get("", response_model=ProductListResponse)
async def get_products(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    platform: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """获取用户的商品列表"""
    storage = get_storage()
    results = storage.get_products_with_recommendations(
        current_user["user_id"],
        limit=limit,
        offset=offset
    )
    
    products = []
    for item in results:
        p = item["product"]
        products.append(ProductResponse(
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
            is_recommended=item["is_recommended"],
            reason=item["reason"],
        ))
    
    # 按平台过滤
    if platform:
        products = [p for p in products if p.platform == platform]
    
    return ProductListResponse(products=products, total=len(products))


@router.get("/recommended", response_model=ProductListResponse)
async def get_recommended_products(
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user)
):
    """获取推荐的商品列表"""
    storage = get_storage()
    results = storage.get_products_with_recommendations(
        current_user["user_id"],
        limit=limit
    )
    
    products = []
    for item in results:
        if not item["is_recommended"]:
            continue
        p = item["product"]
        products.append(ProductResponse(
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
            is_recommended=True,
            reason=item["reason"],
        ))
    
    return ProductListResponse(products=products, total=len(products))


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    current_user: dict = Depends(get_current_user)
):
    """获取商品详情"""
    storage = get_storage()
    product = storage.get_product_by_id(product_id)
    
    if not product:
        raise HTTPException(status_code=404, detail="商品不存在")
    
    return ProductResponse(
        product_id=product.product_id,
        url=product.url,
        platform=product.platform,
        title=product.title or "",
        price=product.price or 0,
        tags_series=product.tags_series or "",
        tags_model=product.tags_model or "",
        tags_type=product.tags_type or "",
        tags_grade=product.tags_grade or "",
        appearance_score=product.appearance_score or 0,
        quality_score=product.quality_score or 0,
        image_path=getattr(product, 'image_path', '') or "",
        created_at=product.created_at,
    )
