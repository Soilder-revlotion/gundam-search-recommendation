"""
邮件服务模块
使用SMTP发送HTML格式的推荐商品邮件
"""
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from email.utils import formataddr
from datetime import datetime
from typing import List, Dict, Optional

from core.storage_service import StorageService


class EmailService:
    """邮件发送服务"""
    
    def __init__(self, storage: StorageService):
        self.storage = storage
    
    def get_config(self) -> Optional[Dict]:
        """获取SMTP配置"""
        return self.storage.get_email_config()
    
    def _format_from_header(self, sender_name: str, sender_email: str) -> str:
        """正确格式化 From 头部（支持中文）"""
        return formataddr((sender_name, sender_email))
    
    def send_recommendation_email(
        self, 
        to_email: str, 
        keyword: str, 
        platform: str, 
        products: List[Dict],
        task_id: str = ""
    ) -> tuple:
        """
        发送推荐商品邮件
        返回: (success: bool, message: str)
        """
        config = self.get_config()
        if not config:
            return False, "邮件服务未配置，请联系管理员"
        
        if not config.get("sender_email") or not config.get("sender_password"):
            return False, "发件邮箱未配置，请联系管理员配置SMTP"
        
        # 渲染邮件内容
        platform_name = "闲鱼" if platform == "xianyu" else "淘宝"
        subject = f"【高达搜索】关键词「{keyword}」的推荐结果"
        html_body = self._render_email_html(keyword, platform_name, products)
        
        try:
            # 创建邮件
            message = MIMEMultipart("alternative")
            message["Subject"] = Header(subject, "utf-8")
            message["From"] = self._format_from_header(config['sender_name'], config['sender_email'])
            message["To"] = to_email
            
            # 添加HTML内容
            html_part = MIMEText(html_body, "html", "utf-8")
            message.attach(html_part)
            
            # 发送邮件 (SSL方式)
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(config["smtp_host"], config["smtp_port"], context=context) as server:
                server.login(config["sender_email"], config["sender_password"])
                server.sendmail(config["sender_email"], to_email, message.as_string())
            
            return True, "邮件发送成功"
        
        except smtplib.SMTPAuthenticationError:
            return False, "SMTP认证失败，请检查邮箱授权码"
        except smtplib.SMTPConnectError:
            return False, "无法连接到SMTP服务器"
        except smtplib.SMTPException as e:
            return False, f"SMTP错误: {str(e)}"
        except Exception as e:
            return False, f"发送失败: {str(e)}"
    
    def _render_email_html(self, keyword: str, platform: str, products: List[Dict]) -> str:
        """渲染HTML邮件模板"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 生成商品列表HTML
        products_html = ""
        for i, p in enumerate(products, 1):
            title = p.get("title", "未知商品")[:50]
            url = p.get("url", "#")
            price = p.get("price", 0)
            grade = p.get("tags_grade", "")
            
            grade_badge = f'<span style="background:#667eea;color:#fff;padding:2px 8px;border-radius:4px;font-size:12px;margin-right:8px;">{grade}</span>' if grade else ''
            
            products_html += f'''
            <tr>
                <td style="padding:12px 16px;border-bottom:1px solid #f1f5f9;">
                    <div style="display:flex;align-items:center;">
                        <span style="color:#94a3b8;margin-right:12px;">{i}.</span>
                        {grade_badge}
                        <span style="color:#1e293b;">{title}</span>
                    </div>
                </td>
                <td style="padding:12px 16px;border-bottom:1px solid #f1f5f9;color:#ef4444;font-weight:bold;">
                    ¥{price}
                </td>
                <td style="padding:12px 16px;border-bottom:1px solid #f1f5f9;">
                    <a href="{url}" style="color:#667eea;text-decoration:none;" target="_blank">查看商品</a>
                </td>
            </tr>
            '''
        
        html = f'''
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>推荐商品通知</title>
</head>
<body style="margin:0;padding:0;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f8fafc;">
    <div style="max-width:600px;margin:0 auto;padding:20px;">
        <!-- 头部 -->
        <div style="background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);padding:30px;border-radius:12px 12px 0 0;text-align:center;">
            <h1 style="margin:0;color:#fff;font-size:24px;">高达模型搜索推荐系统</h1>
            <p style="margin:10px 0 0;color:rgba(255,255,255,0.8);font-size:14px;">您的搜索任务已完成</p>
        </div>
        
        <!-- 内容区 -->
        <div style="background:#fff;padding:30px;border-radius:0 0 12px 12px;box-shadow:0 4px 6px rgba(0,0,0,0.05);">
            <!-- 搜索信息 -->
            <div style="background:#f8fafc;padding:16px;border-radius:8px;margin-bottom:24px;">
                <table style="width:100%;border-collapse:collapse;">
                    <tr>
                        <td style="padding:8px 0;color:#64748b;">搜索关键词：</td>
                        <td style="padding:8px 0;color:#1e293b;font-weight:600;">{keyword}</td>
                    </tr>
                    <tr>
                        <td style="padding:8px 0;color:#64748b;">搜索平台：</td>
                        <td style="padding:8px 0;color:#1e293b;font-weight:600;">{platform}</td>
                    </tr>
                    <tr>
                        <td style="padding:8px 0;color:#64748b;">推荐商品：</td>
                        <td style="padding:8px 0;color:#22c55e;font-weight:600;">{len(products)} 个</td>
                    </tr>
                </table>
            </div>
            
            <!-- 商品列表 -->
            <h2 style="margin:0 0 16px;font-size:18px;color:#1e293b;">推荐商品列表</h2>
            <table style="width:100%;border-collapse:collapse;background:#fff;border-radius:8px;overflow:hidden;border:1px solid #f1f5f9;">
                <thead>
                    <tr style="background:#f8fafc;">
                        <th style="padding:12px 16px;text-align:left;color:#64748b;font-weight:500;">商品名称</th>
                        <th style="padding:12px 16px;text-align:left;color:#64748b;font-weight:500;">价格</th>
                        <th style="padding:12px 16px;text-align:left;color:#64748b;font-weight:500;">操作</th>
                    </tr>
                </thead>
                <tbody>
                    {products_html}
                </tbody>
            </table>
            
            <!-- 底部说明 -->
            <div style="margin-top:24px;padding-top:20px;border-top:1px solid #f1f5f9;text-align:center;">
                <p style="margin:0;color:#94a3b8;font-size:12px;">
                    发送时间：{now}
                </p>
                <p style="margin:8px 0 0;color:#94a3b8;font-size:12px;">
                    此邮件由高达模型搜索推荐系统自动发送，请勿直接回复
                </p>
            </div>
        </div>
    </div>
</body>
</html>
        '''
        return html
    
    def test_connection(self, to_email: str) -> tuple:
        """测试邮件发送（发送测试邮件）"""
        config = self.get_config()
        if not config:
            return False, "邮件服务未配置"
        
        try:
            # 创建测试邮件
            message = MIMEMultipart("alternative")
            message["Subject"] = Header("【高达搜索】邮件推送测试", "utf-8")
            message["From"] = self._format_from_header(config['sender_name'], config['sender_email'])
            message["To"] = to_email
            
            html_body = f'''
            <div style="font-family:sans-serif;padding:20px;">
                <h2 style="color:#667eea;">邮件推送测试成功！</h2>
                <p>如果您收到这封邮件，说明邮件推送功能已正确配置。</p>
                <p style="color:#64748b;font-size:14px;">发送时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
            </div>
            '''
            html_part = MIMEText(html_body, "html", "utf-8")
            message.attach(html_part)
            
            # 发送
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL(config["smtp_host"], config["smtp_port"], context=context) as server:
                server.login(config["sender_email"], config["sender_password"])
                server.sendmail(config["sender_email"], to_email, message.as_string())
            
            return True, "测试邮件已发送，请检查收件箱"
        except Exception as e:
            return False, f"发送失败: {str(e)}"
