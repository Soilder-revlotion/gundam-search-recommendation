"""
搜索相关Pydantic模型
"""
from pydantic import BaseModel
from typing import Optional, List


class SearchRequest(BaseModel):
    """搜索请求"""
    keyword: str
    platform: str  # 'xianyu' 或 'taobao'


class SearchTaskResponse(BaseModel):
    """搜索任务响应"""
    task_id: str
    status: str
    progress: int = 0
    total_products: int = 0
    analyzed_count: int = 0
    recommended_count: int = 0
    keyword: str = ""
    platform: str = ""
    created_at: Optional[str] = None


class SearchHistoryItem(BaseModel):
    """搜索历史项"""
    keyword: str
    platform: str
    searched_at: str


class SearchHistoryResponse(BaseModel):
    """搜索历史响应"""
    history: List[SearchHistoryItem]


class KeywordsResponse(BaseModel):
    """关键词列表响应"""
    keywords: List[str]
