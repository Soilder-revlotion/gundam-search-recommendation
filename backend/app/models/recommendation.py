"""
推荐相关Pydantic模型
"""
from pydantic import BaseModel
from typing import List, Optional
from app.models.product import ProductResponse


class RecommendationItem(BaseModel):
    """推荐项"""
    product: ProductResponse
    score: float
    strategy: str
    explanation: str


class RecommendationResponse(BaseModel):
    """推荐列表响应"""
    recommendations: List[RecommendationItem]
    total: int
    empty_reason: Optional[str] = None


class DataStatusResponse(BaseModel):
    """数据积累状态响应"""
    user_products: int
    user_products_needed: int
    total_products: int
    total_products_needed: int
    total_users: int
    total_users_needed: int
    tagged_products: int = 0
    untagged_products: int = 0
    tags_ready: bool
    search_ready: bool
    series_ready: bool
    hybrid_ready: bool
