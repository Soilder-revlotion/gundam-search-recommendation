"""
邮件相关Pydantic模型
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, List


class EmailSettings(BaseModel):
    """用户邮箱设置"""
    email: Optional[str] = ""
    email_enabled: bool = False


class EmailSettingsUpdate(BaseModel):
    """更新用户邮箱设置请求"""
    email: str
    email_enabled: bool = True


class EmailTestRequest(BaseModel):
    """测试邮件请求"""
    email: str


class EmailConfigRequest(BaseModel):
    """SMTP配置请求（管理员）"""
    smtp_host: str = "smtp.qq.com"
    smtp_port: int = 465
    sender_email: str
    sender_password: str
    sender_name: str = "高达模型搜索系统"


class EmailConfigResponse(BaseModel):
    """SMTP配置响应（不返回密码）"""
    smtp_host: str
    smtp_port: int
    sender_email: str
    sender_name: str
    is_active: bool


class EmailHistoryItem(BaseModel):
    """邮件推送历史项"""
    notification_id: int
    task_id: Optional[str] = ""
    keyword: str
    platform: str
    recommended_count: int
    product_urls: List[str]
    email_to: str
    status: str
    error_message: Optional[str] = ""
    sent_at: Optional[str] = None
    created_at: str


class EmailHistoryResponse(BaseModel):
    """邮件推送历史响应"""
    items: List[EmailHistoryItem]
    total: int


class MessageResponse(BaseModel):
    """通用消息响应"""
    success: bool
    message: str
