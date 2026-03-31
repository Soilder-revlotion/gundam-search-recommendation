"""
商品相关Pydantic模型
"""
from pydantic import BaseModel
from typing import Optional, List


class ProductResponse(BaseModel):
    """商品信息响应"""
    product_id: int
    url: str
    platform: str
    title: str
    price: float
    tags_series: str
    tags_model: str
    tags_type: str
    tags_grade: str
    appearance_score: float
    quality_score: float
    image_path: Optional[str] = ""
    created_at: Optional[str] = None
    is_recommended: Optional[bool] = None
    reason: Optional[str] = None


class ProductListResponse(BaseModel):
    """商品列表响应"""
    products: List[ProductResponse]
    total: int
