"""
邮件相关API路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional

from app.dependencies import get_current_user
from app.models.email import (
    EmailSettings, EmailSettingsUpdate, EmailTestRequest,
    EmailConfigRequest, EmailConfigResponse,
    EmailHistoryItem, EmailHistoryResponse, MessageResponse
)
from app.services.email_service import EmailService
from core.storage_service import StorageService


router = APIRouter(prefix="/email", tags=["邮件推送"])


def get_storage():
    """获取存储服务实例"""
    return StorageService()


def get_email_service(storage: StorageService = Depends(get_storage)):
    """获取邮件服务实例"""
    return EmailService(storage)


# ==================== 用户邮箱设置 ====================

@router.get("/settings", response_model=EmailSettings)
async def get_email_settings(
    user: dict = Depends(get_current_user),
    storage: StorageService = Depends(get_storage)
):
    """获取当前用户的邮箱设置"""
    settings = storage.get_user_email_settings(user["user_id"])
    return EmailSettings(**settings)


@router.put("/settings", response_model=MessageResponse)
async def update_email_settings(
    data: EmailSettingsUpdate,
    user: dict = Depends(get_current_user),
    storage: StorageService = Depends(get_storage)
):
    """更新当前用户的邮箱设置"""
    # 简单验证邮箱格式
    if data.email and "@" not in data.email:
        raise HTTPException(status_code=400, detail="邮箱格式不正确")
    
    success = storage.update_user_email_settings(
        user["user_id"], 
        data.email, 
        data.email_enabled
    )
    if success:
        return MessageResponse(success=True, message="邮箱设置已保存")
    raise HTTPException(status_code=500, detail="保存失败")


# ==================== 测试邮件 ====================

@router.post("/test", response_model=MessageResponse)
async def send_test_email(
    data: EmailTestRequest,
    user: dict = Depends(get_current_user),
    email_service: EmailService = Depends(get_email_service)
):
    """发送测试邮件"""
    if not data.email or "@" not in data.email:
        raise HTTPException(status_code=400, detail="请输入有效的邮箱地址")
    
    success, message = email_service.test_connection(data.email)
    return MessageResponse(success=success, message=message)


# ==================== 推送历史 ====================

@router.get("/history", response_model=EmailHistoryResponse)
async def get_email_history(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    user: dict = Depends(get_current_user),
    storage: StorageService = Depends(get_storage)
):
    """获取当前用户的邮件推送历史"""
    offset = (page - 1) * size
    items = storage.get_user_email_history(user["user_id"], limit=size, offset=offset)
    total = storage.get_email_history_count(user["user_id"])
    
    return EmailHistoryResponse(
        items=[EmailHistoryItem(**item) for item in items],
        total=total
    )


# ==================== 管理员配置 ====================

@router.get("/config", response_model=Optional[EmailConfigResponse])
async def get_email_config(
    user: dict = Depends(get_current_user),
    storage: StorageService = Depends(get_storage)
):
    """获取SMTP配置（仅管理员）"""
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="仅管理员可访问")
    
    config = storage.get_email_config()
    if config:
        return EmailConfigResponse(
            smtp_host=config["smtp_host"],
            smtp_port=config["smtp_port"],
            sender_email=config["sender_email"],
            sender_name=config["sender_name"],
            is_active=config["is_active"],
        )
    return None


@router.post("/config", response_model=MessageResponse)
async def update_email_config(
    data: EmailConfigRequest,
    user: dict = Depends(get_current_user),
    storage: StorageService = Depends(get_storage)
):
    """更新SMTP配置（仅管理员）"""
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="仅管理员可访问")
    
    success = storage.save_email_config(
        smtp_host=data.smtp_host,
        smtp_port=data.smtp_port,
        sender_email=data.sender_email,
        sender_password=data.sender_password,
        sender_name=data.sender_name,
    )
    if success:
        return MessageResponse(success=True, message="SMTP配置已保存")
    raise HTTPException(status_code=500, detail="保存失败")
