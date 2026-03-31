"""
数据模型定义
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class User:
    username: str
    user_id: Optional[int] = None
    created_at: Optional[str] = None


@dataclass
class Product:
    url: str
    platform: str  # "xianyu" 或 "taobao"
    title: str = ""
    price: float = 0.0
    # 标签
    tags_series: str = ""   # 所属作品（SEED/00/UC等）
    tags_model: str = ""    # 机体名称（自由高达等）
    tags_type: str = ""     # 机体类型（主角机/量产机等）
    tags_grade: str = ""    # 系列（HG/RG/MG/PG/MB等）
    # 评分
    appearance_score: float = 0.0  # 颜值评分 0-5
    quality_score: float = 0.0     # 素质评分 0-5
    # 元数据
    product_id: Optional[int] = None
    created_at: Optional[str] = None


@dataclass
class SearchRecord:
    user_id: int
    keyword: str
    platform: str
    record_id: Optional[int] = None
    searched_at: Optional[str] = None


@dataclass
class Recommendation:
    user_id: int
    product_id: int
    is_recommended: bool
    reason: str = ""
    recommendation_id: Optional[int] = None
    created_at: Optional[str] = None


@dataclass
class RecommendationResult:
    """推荐系统输出的结果"""
    product: Product
    score: float = 0.0
    strategy: str = ""  # "tags" / "search" / "series" / "hybrid"
    explanation: str = ""
