"""
高达模型智能搜索推荐系统 - PPT 生成脚本
生成一个专业的演示文稿，用于讲解系统功能和技术栈
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# ========== 颜色主题 ==========
PRIMARY = RGBColor(0x1A, 0x56, 0xDB)       # 主色 - 深蓝
SECONDARY = RGBColor(0x00, 0x96, 0xC7)     # 辅色 - 亮蓝
ACCENT = RGBColor(0xFF, 0x6B, 0x35)        # 强调 - 橙色
DARK = RGBColor(0x1E, 0x29, 0x3B)          # 深色文字
GRAY = RGBColor(0x64, 0x74, 0x8B)          # 灰色文字
LIGHT_GRAY = RGBColor(0xF1, 0xF5, 0xF9)   # 浅灰背景
WHITE = RGBColor(0xFF, 0xFF, 0xFF)         # 白色
GREEN = RGBColor(0x10, 0xB9, 0x81)         # 绿色
RED = RGBColor(0xEF, 0x44, 0x44)           # 红色
PURPLE = RGBColor(0x8B, 0x5C, 0xF6)       # 紫色

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def add_background(slide, color=WHITE):
    """为幻灯片添加纯色背景"""
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_shape(slide, left, top, width, height, fill_color=None, line_color=None, shape_type=MSO_SHAPE.RECTANGLE):
    """添加形状"""
    shape = slide.shapes.add_shape(shape_type, left, top, width, height)
    if fill_color:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill_color
    else:
        shape.fill.background()
    if line_color:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(1)
    else:
        shape.line.fill.background()
    return shape


def add_textbox(slide, left, top, width, height, text, font_size=18, color=DARK, bold=False, alignment=PP_ALIGN.LEFT, font_name="Microsoft YaHei"):
    """添加文本框"""
    txBox = slide.shapes.add_textbox(left, top, width, height)
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    return txBox


def add_paragraph(text_frame, text, font_size=16, color=DARK, bold=False, alignment=PP_ALIGN.LEFT, space_before=Pt(4), space_after=Pt(4), font_name="Microsoft YaHei"):
    """在已有文本框添加段落"""
    p = text_frame.add_paragraph()
    p.text = text
    p.font.size = Pt(font_size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.font.name = font_name
    p.alignment = alignment
    p.space_before = space_before
    p.space_after = space_after
    return p


def add_card(slide, left, top, width, height, title, content_lines, icon_color=PRIMARY, title_size=16, content_size=13):
    """添加卡片式内容块"""
    # 卡片背景（白色带圆角效果）
    card = add_shape(slide, left, top, width, height, fill_color=WHITE, line_color=RGBColor(0xE2, 0xE8, 0xF0))
    # 左侧彩条
    add_shape(slide, left, top, Inches(0.06), height, fill_color=icon_color)
    # 标题
    add_textbox(slide, left + Inches(0.25), top + Inches(0.1), width - Inches(0.35), Inches(0.4),
                title, font_size=title_size, color=DARK, bold=True)
    # 内容
    tx = slide.shapes.add_textbox(left + Inches(0.25), top + Inches(0.5), width - Inches(0.35), height - Inches(0.6))
    tf = tx.text_frame
    tf.word_wrap = True
    for i, line in enumerate(content_lines):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(content_size)
        p.font.color.rgb = GRAY
        p.font.name = "Microsoft YaHei"
        p.space_before = Pt(2)
        p.space_after = Pt(2)
    return card


def add_top_bar(slide, title_text):
    """添加页面顶部标题栏"""
    # 顶部蓝色条
    add_shape(slide, Inches(0), Inches(0), Inches(13.333), Inches(1.0), fill_color=PRIMARY)
    # 标题文字
    add_textbox(slide, Inches(0.6), Inches(0.2), Inches(12), Inches(0.6),
                title_text, font_size=28, color=WHITE, bold=True)


def add_page_number(slide, num, total):
    """添加页码"""
    add_textbox(slide, Inches(12.2), Inches(7.1), Inches(1), Inches(0.3),
                f"{num}/{total}", font_size=10, color=GRAY, alignment=PP_ALIGN.RIGHT)


# ===================================================================
# 第1页：封面
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])  # 空白布局
add_background(slide, WHITE)

# 顶部装饰条
add_shape(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.08), fill_color=PRIMARY)

# 左侧蓝色块
add_shape(slide, Inches(0), Inches(0.08), Inches(0.5), Inches(7.42), fill_color=PRIMARY)

# 中间内容区
add_textbox(slide, Inches(1.5), Inches(1.5), Inches(10), Inches(0.6),
            "高达模型智能搜索推荐系统", font_size=42, color=DARK, bold=True)

# 副标题
add_textbox(slide, Inches(1.5), Inches(2.3), Inches(10), Inches(0.5),
            "Gundam Model Intelligent Search & Recommendation System", font_size=20, color=GRAY)

# 分割线
add_shape(slide, Inches(1.5), Inches(3.0), Inches(3), Inches(0.04), fill_color=ACCENT)

# 技术栈标签
tags = ["FastAPI", "Vue 3", "TypeScript", "SQLite", "Playwright", "AI (Qwen VL)", "SMTP"]
for i, tag in enumerate(tags):
    x = Inches(1.5) + Inches(i * 1.5)
    y = Inches(3.5)
    shape = add_shape(slide, x, y, Inches(1.35), Inches(0.4), fill_color=LIGHT_GRAY)
    add_textbox(slide, x, y + Inches(0.05), Inches(1.35), Inches(0.3),
                tag, font_size=11, color=PRIMARY, bold=True, alignment=PP_ALIGN.CENTER)

# 底部信息
add_textbox(slide, Inches(1.5), Inches(5.5), Inches(5), Inches(0.35),
            "基于 Python + Vue 3 全栈开发", font_size=16, color=GRAY)
add_textbox(slide, Inches(1.5), Inches(5.9), Inches(5), Inches(0.35),
            "AI驱动 | 自动化搜索 | 智能推荐 | 邮件推送", font_size=14, color=GRAY)

TOTAL_PAGES = 15

# ===================================================================
# 第2页：目录
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "目录 Contents")

items = [
    ("01", "项目概述", "系统背景、目标与核心价值"),
    ("02", "技术架构", "技术栈选型、系统分层架构"),
    ("03", "核心功能模块", "五大功能模块详解"),
    ("04", "用户管理与认证", "注册登录、JWT认证、权限控制"),
    ("05", "自动化搜索引擎", "Playwright浏览器自动化、反检测"),
    ("06", "AI智能分析", "商品分析、标签生成、评分"),
    ("07", "推荐算法系统", "协同过滤、四种推荐策略"),
    ("08", "邮件推送服务", "SMTP配置、HTML邮件模板"),
    ("09", "数据库设计", "SQLite表结构、ER关系"),
    ("10", "前端界面展示", "Vue 3 + Element Plus 页面"),
    ("11", "API接口设计", "RESTful API 接口清单"),
    ("12", "系统工作流程", "完整搜索-分析-推荐-推送链路"),
    ("13", "项目亮点与创新", "技术亮点与设计创新"),
    ("14", "总结与展望", "系统总结与未来规划"),
]

col1_items = items[:7]
col2_items = items[7:]

for i, (num, title, desc) in enumerate(col1_items):
    y = Inches(1.3) + Inches(i * 0.8)
    # 序号
    shape = add_shape(slide, Inches(0.6), y, Inches(0.55), Inches(0.55), fill_color=PRIMARY, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    add_textbox(slide, Inches(0.6), y + Inches(0.08), Inches(0.55), Inches(0.4),
                num, font_size=16, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(1.3), y + Inches(0.02), Inches(4.5), Inches(0.3),
                title, font_size=15, color=DARK, bold=True)
    add_textbox(slide, Inches(1.3), y + Inches(0.3), Inches(4.5), Inches(0.25),
                desc, font_size=11, color=GRAY)

for i, (num, title, desc) in enumerate(col2_items):
    y = Inches(1.3) + Inches(i * 0.8)
    shape = add_shape(slide, Inches(7.0), y, Inches(0.55), Inches(0.55), fill_color=SECONDARY, shape_type=MSO_SHAPE.ROUNDED_RECTANGLE)
    add_textbox(slide, Inches(7.0), y + Inches(0.08), Inches(0.55), Inches(0.4),
                num, font_size=16, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(7.7), y + Inches(0.02), Inches(4.5), Inches(0.3),
                title, font_size=15, color=DARK, bold=True)
    add_textbox(slide, Inches(7.7), y + Inches(0.3), Inches(4.5), Inches(0.25),
                desc, font_size=11, color=GRAY)

add_page_number(slide, 2, TOTAL_PAGES)


# ===================================================================
# 第3页：项目概述
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "01  项目概述")

# 项目背景
add_card(slide, Inches(0.5), Inches(1.3), Inches(6.0), Inches(2.5),
         "项目背景",
         [
             "高达模型（Gunpla）市场规模庞大，二手交易平台",
             "（如闲鱼）和电商平台（如淘宝）上商品繁多。",
             "",
             "用户在筛选和购买时面临以下痛点：",
             "  - 商品信息分散，筛选效率低",
             "  - 难以判断二手商品品质与性价比",
             "  - 缺少个性化推荐，难发现心仪商品",
         ], icon_color=PRIMARY)

# 系统目标
add_card(slide, Inches(6.9), Inches(1.3), Inches(6.0), Inches(2.5),
         "系统目标",
         [
             "构建一个 AI 驱动的高达模型智能搜索推荐平台：",
             "",
             "  1. 自动化搜索：替代人工浏览，批量采集商品",
             "  2. AI 智能分析：视觉模型自动评估商品品质",
             "  3. 个性化推荐：协同过滤推荐最匹配的商品",
             "  4. 消息推送：搜索完成自动邮件通知用户",
         ], icon_color=SECONDARY)

# 核心价值
values = [
    ("效率提升", "自动化采集+AI分析\n节省 90% 人工筛选时间", PRIMARY),
    ("智能决策", "多维AI评分体系\n辅助用户科学购买决策", SECONDARY),
    ("个性推荐", "四层协同过滤算法\n精准匹配用户偏好", GREEN),
    ("即时通知", "搜索完成邮件推送\n不错过任何好商品", ACCENT),
]

for i, (title, desc, color) in enumerate(values):
    x = Inches(0.5) + Inches(i * 3.2)
    y = Inches(4.2)
    card = add_shape(slide, x, y, Inches(2.9), Inches(2.8), fill_color=LIGHT_GRAY)
    # 顶部色块
    add_shape(slide, x, y, Inches(2.9), Inches(0.55), fill_color=color)
    add_textbox(slide, x, y + Inches(0.1), Inches(2.9), Inches(0.35),
                title, font_size=17, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    # 描述
    tx = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.7), Inches(2.6), Inches(2.0))
    tf = tx.text_frame
    tf.word_wrap = True
    for line in desc.split('\n'):
        p = tf.paragraphs[0] if tf.paragraphs[0].text == '' else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(13)
        p.font.color.rgb = DARK
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER

add_page_number(slide, 3, TOTAL_PAGES)


# ===================================================================
# 第4页：技术架构
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "02  技术架构")

# 左侧 - 技术栈选型
add_textbox(slide, Inches(0.5), Inches(1.2), Inches(3), Inches(0.4),
            "技术栈选型", font_size=20, color=DARK, bold=True)

tech_items = [
    ("后端框架", "FastAPI (Python)", "异步高性能 Web 框架"),
    ("前端框架", "Vue 3 + TypeScript", "响应式组件化 UI"),
    ("UI 组件库", "Element Plus", "企业级 Vue 3 组件"),
    ("构建工具", "Vite", "极速前端构建"),
    ("数据库", "SQLite", "轻量嵌入式关系数据库"),
    ("浏览器引擎", "Playwright", "跨平台自动化"),
    ("AI 模型", "Qwen-VL-Max", "阿里云视觉语言模型"),
    ("认证方案", "JWT + bcrypt", "Token 认证 + 密码加密"),
    ("邮件服务", "SMTP (QQ邮箱)", "SSL 安全邮件发送"),
]

for i, (cat, tech, desc) in enumerate(tech_items):
    y = Inches(1.7) + Inches(i * 0.58)
    add_shape(slide, Inches(0.5), y, Inches(1.4), Inches(0.45), fill_color=PRIMARY)
    add_textbox(slide, Inches(0.5), y + Inches(0.07), Inches(1.4), Inches(0.3),
                cat, font_size=11, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    add_textbox(slide, Inches(2.05), y + Inches(0.02), Inches(2.2), Inches(0.22),
                tech, font_size=12, color=DARK, bold=True)
    add_textbox(slide, Inches(2.05), y + Inches(0.24), Inches(2.5), Inches(0.2),
                desc, font_size=9, color=GRAY)

# 右侧 - 系统分层架构图
add_textbox(slide, Inches(5.5), Inches(1.2), Inches(5), Inches(0.4),
            "系统分层架构", font_size=20, color=DARK, bold=True)

layers = [
    ("用户层", "Web 浏览器 (Chrome/Edge/Firefox)", WHITE, PRIMARY),
    ("表现层", "Vue 3 + Element Plus + TypeScript + Vite", RGBColor(0xDB, 0xEA, 0xFE), PRIMARY),
    ("API 网关层", "FastAPI Router + JWT 认证 + CORS", RGBColor(0xCC, 0xFB, 0xF1), SECONDARY),
    ("业务逻辑层", "搜索服务 | AI 服务 | 推荐服务 | 邮件服务", RGBColor(0xFE, 0xF3, 0xC7), ACCENT),
    ("数据访问层", "StorageService (SQLite3 ORM)", RGBColor(0xED, 0xE9, 0xFE), PURPLE),
    ("数据存储层", "SQLite (database.db) | JSON文件 | 截图文件", RGBColor(0xFC, 0xE7, 0xF3), RED),
    ("外部服务层", "阿里云百炼API | 闲鱼/淘宝 | QQ邮箱SMTP", LIGHT_GRAY, GRAY),
]

for i, (name, detail, bg_color, text_color) in enumerate(layers):
    y = Inches(1.7) + Inches(i * 0.78)
    # 层背景
    add_shape(slide, Inches(5.5), y, Inches(7.3), Inches(0.65), fill_color=bg_color, line_color=RGBColor(0xCB, 0xD5, 0xE1))
    # 层名称
    add_textbox(slide, Inches(5.7), y + Inches(0.05), Inches(1.5), Inches(0.25),
                name, font_size=12, color=text_color, bold=True)
    # 层描述
    add_textbox(slide, Inches(7.2), y + Inches(0.05), Inches(5.3), Inches(0.55),
                detail, font_size=11, color=DARK)
    # 下箭头（除最后一层）
    if i < len(layers) - 1:
        add_textbox(slide, Inches(8.8), y + Inches(0.5), Inches(1), Inches(0.3),
                    "▼", font_size=12, color=GRAY, alignment=PP_ALIGN.CENTER)

add_page_number(slide, 4, TOTAL_PAGES)


# ===================================================================
# 第5页：核心功能模块总览
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "03  核心功能模块")

add_textbox(slide, Inches(0.5), Inches(1.2), Inches(12), Inches(0.4),
            "系统由五大核心功能模块组成，涵盖从用户管理到智能推送的完整链路",
            font_size=15, color=GRAY)

modules = [
    ("用户管理", "注册 / 登录\nJWT Token认证\n角色权限控制\nbcrypt密码加密", PRIMARY,
     ["用户名+密码注册", "JWT 7天有效期", "管理员/普通用户"]),
    ("自动化搜索", "Playwright自动化\n关键词搜索采集\n多平台支持\n反检测机制", SECONDARY,
     ["支持闲鱼+淘宝", "自动截图采集", "模拟人工延迟"]),
    ("AI 智能分析", "商品推荐判断\n自动标签生成\n颜值/素质评分\nQwen-VL视觉模型", GREEN,
     ["视觉模型分析截图", "生成4维标签", "0-5分双维评分"]),
    ("智能推荐", "标签推荐\n搜索关联推荐\n系列推荐\n混合推荐", PURPLE,
     ["4种推荐策略", "协同过滤算法", "加权综合评分"]),
    ("邮件推送", "搜索完成触发\nHTML邮件模板\nSMTP安全发送\n推送历史记录", ACCENT,
     ["自动异步推送", "管理员配置SMTP", "用户自助设置"]),
]

for i, (title, features, color, details) in enumerate(modules):
    x = Inches(0.3) + Inches(i * 2.56)
    y = Inches(1.8)
    
    # 模块卡片
    card = add_shape(slide, x, y, Inches(2.4), Inches(5.3), fill_color=WHITE, line_color=RGBColor(0xE2, 0xE8, 0xF0))
    
    # 顶部色块+标题
    add_shape(slide, x, y, Inches(2.4), Inches(0.6), fill_color=color)
    add_textbox(slide, x, y + Inches(0.12), Inches(2.4), Inches(0.4),
                title, font_size=18, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    
    # 特性列表
    tx = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.75), Inches(2.1), Inches(2.0))
    tf = tx.text_frame
    tf.word_wrap = True
    for j, line in enumerate(features.split('\n')):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.text = "  " + line
        p.font.size = Pt(12)
        p.font.color.rgb = DARK
        p.font.name = "Microsoft YaHei"
        p.space_before = Pt(6)
        p.space_after = Pt(6)
    
    # 分割线
    add_shape(slide, x + Inches(0.2), y + Inches(2.65), Inches(2.0), Inches(0.02), fill_color=LIGHT_GRAY)
    
    # 关键指标
    add_textbox(slide, x + Inches(0.15), y + Inches(2.8), Inches(2.1), Inches(0.3),
                "关键特点", font_size=11, color=color, bold=True)
    tx2 = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(3.1), Inches(2.1), Inches(2.0))
    tf2 = tx2.text_frame
    tf2.word_wrap = True
    for j, detail in enumerate(details):
        p = tf2.paragraphs[0] if j == 0 else tf2.add_paragraph()
        p.text = "• " + detail
        p.font.size = Pt(11)
        p.font.color.rgb = GRAY
        p.font.name = "Microsoft YaHei"
        p.space_before = Pt(4)

# 底部连接箭头
for i in range(4):
    x = Inches(2.7) + Inches(i * 2.56)
    add_textbox(slide, x, Inches(3.8), Inches(0.5), Inches(0.4),
                "→", font_size=24, color=GRAY, bold=True, alignment=PP_ALIGN.CENTER)

add_page_number(slide, 5, TOTAL_PAGES)


# ===================================================================
# 第6页：用户管理与认证
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "04  用户管理与认证")

# 认证流程
add_card(slide, Inches(0.5), Inches(1.3), Inches(6.0), Inches(2.8),
         "JWT 认证流程",
         [
             "1. 用户提交用户名+密码 → POST /api/auth/login",
             "2. 后端验证密码（bcrypt 哈希比对）",
             "3. 验证通过 → 生成 JWT Token（有效期7天）",
             "4. Token 包含：user_id, username, role, exp",
             "5. 前端存储 Token → 每次请求携带 Authorization",
             "6. 后端 Depends(get_current_user) 统一鉴权",
             "",
             "密码安全：bcrypt 加盐哈希，不可逆",
         ], icon_color=PRIMARY, content_size=12)

# 权限控制
add_card(slide, Inches(6.9), Inches(1.3), Inches(6.0), Inches(2.8),
         "角色与权限控制",
         [
             "系统支持两种用户角色：",
             "",
             "普通用户 (role='user')",
             "  - 搜索商品、查看推荐、设置邮箱",
             "  - 查看推送历史、发送测试邮件",
             "",
             "管理员 (role='admin')",
             "  - 拥有普通用户全部权限",
             "  - 配置 SMTP 邮件服务器",
             "  - 管理系统级设置",
         ], icon_color=ACCENT, content_size=12)

# 数据库字段
add_card(slide, Inches(0.5), Inches(4.4), Inches(6.0), Inches(2.6),
         "Users 表结构",
         [
             "user_id       INTEGER  PRIMARY KEY  (自增主键)",
             "username      TEXT     UNIQUE       (用户名)",
             "password_hash TEXT                  (bcrypt哈希)",
             "role          TEXT     DEFAULT user (角色)",
             "email         TEXT                  (邮箱地址)",
             "email_enabled INTEGER  DEFAULT 0   (推送开关)",
             "created_at    TEXT                  (注册时间)",
         ], icon_color=SECONDARY, content_size=11)

# API 接口
add_card(slide, Inches(6.9), Inches(4.4), Inches(6.0), Inches(2.6),
         "认证 API 接口",
         [
             "POST /api/auth/register",
             "  → 用户注册（用户名+密码）",
             "",
             "POST /api/auth/login",
             "  → 用户登录，返回 JWT Token",
             "",
             "GET  /api/auth/me",
             "  → 获取当前用户信息（需 Token）",
             "",
             "管理员创建：python create_admin.py",
         ], icon_color=GREEN, content_size=11)

add_page_number(slide, 6, TOTAL_PAGES)


# ===================================================================
# 第7页：自动化搜索引擎
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "05  自动化搜索引擎")

# Playwright 自动化
add_card(slide, Inches(0.5), Inches(1.3), Inches(6.0), Inches(3.0),
         "Playwright 浏览器自动化",
         [
             "核心技术：Microsoft Playwright (Chromium内核)",
             "",
             "自动化流程：",
             "  1. 启动浏览器实例（非无头模式）",
             "  2. 加载平台登录状态（Cookie/Session）",
             "  3. 自动输入搜索关键词",
             "  4. 遍历搜索结果页面",
             "  5. 逐个商品页面截图",
             "  6. 截图传给 AI 模型分析",
             "",
             "支持平台：闲鱼 (goofish.com) | 淘宝 (taobao.com)",
         ], icon_color=PRIMARY, content_size=12)

# 反检测机制
add_card(slide, Inches(6.9), Inches(1.3), Inches(6.0), Inches(3.0),
         "反检测与人工行为模拟",
         [
             "隐藏自动化特征：",
             "  navigator.webdriver = undefined",
             "  disable-blink-features=AutomationControlled",
             "",
             "延迟策略（模拟真实用户操作）：",
             "  页面加载等待：2.0 ~ 4.0 秒",
             "  打字间隔：    0.08 ~ 0.25 秒",
             "  点击前等待：  0.3 ~ 0.8 秒",
             "  搜索后等待：  3.0 ~ 5.0 秒",
             "",
             "所有延迟使用随机值，避免模式识别",
         ], icon_color=RED, content_size=12)

# 后台异步任务
add_card(slide, Inches(0.5), Inches(4.6), Inches(6.0), Inches(2.5),
         "后台异步任务机制",
         [
             "FastAPI BackgroundTasks 实现：",
             "",
             "  POST /search/start → 立即返回 task_id",
             "  后台线程执行搜索+分析任务",
             "  前端每秒轮询 GET /search/status/{task_id}",
             "  实时显示进度百分比和日志",
             "",
             "优势：用户无需等待，可查看实时进度",
         ], icon_color=SECONDARY, content_size=12)

# 登录状态管理
add_card(slide, Inches(6.9), Inches(4.6), Inches(6.0), Inches(2.5),
         "登录状态持久化",
         [
             "首次登录：浏览器打开平台 → 用户手动登录",
             "",
             "状态保存：",
             "  Playwright storage_state() → JSON 文件",
             "  闲鱼：data/auth_xianyu.json",
             "  淘宝：data/auth_taobao.json",
             "",
             "后续使用：自动加载登录状态，免重复登录",
         ], icon_color=GREEN, content_size=12)

add_page_number(slide, 7, TOTAL_PAGES)


# ===================================================================
# 第8页：AI 智能分析
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "06  AI 智能分析")

# 商品分析
add_card(slide, Inches(0.5), Inches(1.3), Inches(4.0), Inches(2.8),
         "商品推荐分析",
         [
             "模型：Qwen-VL-Max（视觉模型）",
             "",
             "输入：商品截图 + 分析提示词",
             "输出：推荐/不推荐 + 原因",
             "",
             "分析维度（闲鱼）：",
             "  配件齐全度、氧化程度",
             "  商家信用、价格合理性",
             "",
             "分析维度（淘宝）：",
             "  价格、全新度、包装状态",
             "  店铺评分、销量",
         ], icon_color=PRIMARY, content_size=11)

# 标签生成
add_card(slide, Inches(4.8), Inches(1.3), Inches(4.0), Inches(2.8),
         "自动标签生成",
         [
             "模型：Qwen-Plus（文本模型，更快）",
             "",
             "输入：商品标题 + 搜索关键词",
             "输出：JSON 格式四维标签",
             "",
             '  "series": "机动战士高达SEED"',
             '  "model":  "自由高达"',
             '  "type":   "主角机"',
             '  "grade":  "MG"',
             "",
             "用途：推荐算法的核心输入数据",
         ], icon_color=GREEN, content_size=11)

# 颜值评分
add_card(slide, Inches(9.1), Inches(1.3), Inches(3.8), Inches(2.8),
         "双维度评分",
         [
             "模型：Qwen-VL-Max",
             "",
             "输入：商品截图",
             "输出：0~5 分双维评分",
             "",
             "  appearance: 4.5",
             "  （外观设计美感）",
             "",
             "  quality: 4.0",
             "  （可动性/细节/做工）",
             "",
             "用途：混合推荐的评分权重",
         ], icon_color=PURPLE, content_size=11)

# AI服务架构
add_card(slide, Inches(0.5), Inches(4.4), Inches(12.4), Inches(2.7),
         "AI 服务架构 —— 阿里云百炼 API (DashScope)",
         [
             "API地址：https://dashscope.aliyuncs.com/compatible-mode/v1     |     兼容 OpenAI SDK 协议",
             "",
             "┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐",
             "│  商品截图输入    │────→│  Qwen-VL-Max    │────→│  推荐/不推荐    │",
             "│  (Base64编码)    │     │  (视觉语言模型)  │     │  + 分析原因     │",
             "└─────────────────┘     └─────────────────┘     └─────────────────┘",
             "",
             "┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐",
             "│  商品标题文本    │────→│  Qwen-Plus      │────→│  四维标签JSON   │",
             "│  + 搜索关键词    │     │  (纯文本模型)    │     │  + 双维评分     │",
             "└─────────────────┘     └─────────────────┘     └─────────────────┘",
         ], icon_color=ACCENT, content_size=10)

add_page_number(slide, 8, TOTAL_PAGES)


# ===================================================================
# 第9页：推荐算法系统
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "07  推荐算法系统")

# 四种推荐策略
strategies = [
    ("标签推荐", "Tags-based", "基于用户历史偏好标签", PRIMARY,
     [
         "分析用户推荐商品的标签频率",
         "权重: 系列40% + 机体40% + 类型20%",
         "阈值: 用户需≥3个推荐商品",
         "案例: 喜欢SEED系列→推荐同系列",
     ]),
    ("搜索关联", "Search-based", "基于用户搜索关键词协同过滤", SECONDARY,
     [
         "关键词共现分析",
         "搜了A的人也搜了B→推荐B的商品",
         "阈值: 系统需≥2个用户",
         "案例: 搜自由高达→推荐强袭自由",
     ]),
    ("系列推荐", "Series-based", "同机体不同等级版本推荐", GREEN,
     [
         "系列优先级: HG<RG<MG<PG<MB",
         "推荐更高级版本",
         "阈值: 同机体需≥2种系列",
         "案例: 有HG→推荐MG/PG版本",
     ]),
    ("混合推荐", "Hybrid", "融合多策略综合评分排序", ACCENT,
     [
         "标签30% + 搜索25% + 系列15%",
         "+ 颜值15% + 素质15%",
         "阈值: 数据库需≥10个商品",
         "返回 Top 20 综合推荐",
     ]),
]

for i, (name, eng, desc, color, details) in enumerate(strategies):
    x = Inches(0.3) + Inches(i * 3.25)
    y = Inches(1.2)
    
    # 策略卡片
    card = add_shape(slide, x, y, Inches(3.05), Inches(3.8), fill_color=WHITE, line_color=RGBColor(0xE2, 0xE8, 0xF0))
    add_shape(slide, x, y, Inches(3.05), Inches(0.08), fill_color=color)
    
    # 标题
    add_textbox(slide, x + Inches(0.15), y + Inches(0.2), Inches(2.8), Inches(0.35),
                f"{name} ({eng})", font_size=15, color=color, bold=True)
    add_textbox(slide, x + Inches(0.15), y + Inches(0.55), Inches(2.8), Inches(0.3),
                desc, font_size=11, color=GRAY)
    
    # 分割线
    add_shape(slide, x + Inches(0.15), y + Inches(0.9), Inches(2.75), Inches(0.02), fill_color=LIGHT_GRAY)
    
    # 详细说明
    tx = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(1.0), Inches(2.75), Inches(2.7))
    tf = tx.text_frame
    tf.word_wrap = True
    for j, detail in enumerate(details):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.text = "• " + detail
        p.font.size = Pt(11)
        p.font.color.rgb = DARK
        p.font.name = "Microsoft YaHei"
        p.space_before = Pt(6)
        p.space_after = Pt(2)

# 混合推荐公式
add_card(slide, Inches(0.3), Inches(5.2), Inches(12.7), Inches(2.0),
         "混合推荐综合评分公式",
         [
             "final_score = tag_score × 0.30 + search_score × 0.25 + series_score × 0.15 + (appearance/5.0) × 0.15 + (quality/5.0) × 0.15",
             "",
             "数据积累阈值：min_user_products=3 | min_total_users=2 | min_series_variants=2 | min_total_products=10",
             "等级优先级映射：HG(1) → RG(3) → MG(5) → MGEX(6) → MEGA(7) → PG(8) → MB(9)",
         ], icon_color=PURPLE, content_size=12)

add_page_number(slide, 9, TOTAL_PAGES)


# ===================================================================
# 第10页：邮件推送服务
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "08  邮件推送服务")

# 推送流程
add_card(slide, Inches(0.5), Inches(1.3), Inches(6.0), Inches(3.0),
         "自动推送流程",
         [
             "触发条件：搜索任务完成 & 用户已启用推送",
             "",
             "流程步骤：",
             "  1. 搜索任务完成 → 检查用户邮箱设置",
             "  2. 查询该任务的推荐商品列表",
             "  3. 生成 HTML 格式邮件内容",
             "  4. 通过 SMTP SSL 连接发送邮件",
             "  5. 记录推送状态到数据库",
             "",
             "异步执行：不阻塞搜索结果的返回",
             "错误处理：发送失败自动记录错误信息",
         ], icon_color=PRIMARY, content_size=12)

# SMTP配置
add_card(slide, Inches(6.9), Inches(1.3), Inches(6.0), Inches(3.0),
         "SMTP 邮件服务配置",
         [
             "服务商：QQ 邮箱 SMTP",
             "地  址：smtp.qq.com:465 (SSL加密)",
             "",
             "两级配置体系：",
             "",
             "  管理员配置（系统级）：",
             "    SMTP服务器 | 端口 | 发件邮箱",
             "    授权码 | 发件人名称",
             "",
             "  用户配置（个人级）：",
             "    接收邮箱地址 | 推送开关",
         ], icon_color=ACCENT, content_size=12)

# 邮件内容示例
add_card(slide, Inches(0.5), Inches(4.6), Inches(6.0), Inches(2.5),
         "HTML 邮件模板",
         [
             "邮件主题：【高达搜索】关键词「XXX」的推荐结果",
             "",
             "邮件内容包含：",
             "  - 搜索关键词 / 搜索平台",
             "  - 推荐商品数量",
             "  - 商品列表（标题 + 价格 + 链接）",
             "  - 专业 HTML 排版，中文编码支持",
             "  - RFC3322 标准邮件头（解决中文乱码）",
         ], icon_color=SECONDARY, content_size=12)

# API接口
add_card(slide, Inches(6.9), Inches(4.6), Inches(6.0), Inches(2.5),
         "邮件推送 API",
         [
             "GET  /api/email/settings     获取邮箱设置",
             "PUT  /api/email/settings     更新邮箱和推送开关",
             "POST /api/email/test         发送测试邮件",
             "GET  /api/email/history      推送历史（分页）",
             "GET  /api/email/config       获取SMTP配置（管理员）",
             "POST /api/email/config       更新SMTP配置（管理员）",
         ], icon_color=GREEN, content_size=12)

add_page_number(slide, 10, TOTAL_PAGES)


# ===================================================================
# 第11页：数据库设计
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "09  数据库设计")

add_textbox(slide, Inches(0.5), Inches(1.15), Inches(12), Inches(0.35),
            "SQLite 轻量级关系数据库  |  数据文件：data/database.db  |  6张核心数据表",
            font_size=14, color=GRAY)

# 表格 - users
tables = [
    ("users", "用户表", [
        "user_id (PK), username (UNIQUE)",
        "password_hash, role, email",
        "email_enabled, created_at",
    ], PRIMARY),
    ("search_tasks", "搜索任务表", [
        "task_id (PK), user_id (FK)",
        "keyword, platform, status",
        "progress, total/analyzed/recommended",
        "created_at, updated_at",
    ], SECONDARY),
    ("products", "商品表", [
        "product_id (PK), url (UNIQUE)",
        "platform, title, price",
        "tags: series/model/type/grade",
        "scores: appearance/quality",
        "image_path, created_at",
    ], GREEN),
    ("recommendations", "推荐记录表", [
        "recommendation_id (PK)",
        "user_id (FK), product_id (FK)",
        "is_recommended, reason",
        "task_id, created_at",
    ], PURPLE),
    ("email_notifications", "邮件推送记录", [
        "notification_id (PK)",
        "user_id (FK), task_id",
        "keyword, platform, email_to",
        "recommended_count, product_urls",
        "status, error_message, sent_at",
    ], ACCENT),
    ("email_config", "SMTP配置表", [
        "config_id (PK)",
        "smtp_host, smtp_port",
        "sender_email, sender_password",
        "sender_name, is_active",
        "updated_at",
    ], RED),
]

for i, (name, desc, fields, color) in enumerate(tables):
    col = i % 3
    row = i // 3
    x = Inches(0.3) + Inches(col * 4.3)
    y = Inches(1.6) + Inches(row * 3.0)
    
    card = add_shape(slide, x, y, Inches(4.1), Inches(2.7), fill_color=WHITE, line_color=RGBColor(0xE2, 0xE8, 0xF0))
    add_shape(slide, x, y, Inches(4.1), Inches(0.5), fill_color=color)
    add_textbox(slide, x + Inches(0.1), y + Inches(0.08), Inches(3.9), Inches(0.35),
                f"{name}  —  {desc}", font_size=14, color=WHITE, bold=True)
    
    tx = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.6), Inches(3.8), Inches(2.0))
    tf = tx.text_frame
    tf.word_wrap = True
    for j, field in enumerate(fields):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.text = field
        p.font.size = Pt(11)
        p.font.color.rgb = DARK
        p.font.name = "Microsoft YaHei"
        p.space_before = Pt(4)
        p.space_after = Pt(2)

add_page_number(slide, 11, TOTAL_PAGES)


# ===================================================================
# 第12页：前端界面展示
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "10  前端界面展示")

add_textbox(slide, Inches(0.5), Inches(1.15), Inches(12), Inches(0.35),
            "Vue 3 + Element Plus + TypeScript  |  Vite 构建  |  响应式设计",
            font_size=14, color=GRAY)

pages = [
    ("LoginView.vue", "登录页面", [
        "用户名 + 密码登录",
        "注册新用户",
        "JWT Token 存储",
    ], PRIMARY),
    ("SearchView.vue", "搜索页面", [
        "Google 风格搜索界面",
        "历史关键词自动补全",
        "闲鱼/淘宝平台切换",
        "搜索进度条实时显示",
    ], SECONDARY),
    ("ResultsView.vue", "搜索结果", [
        "商品卡片列表",
        "推荐/不推荐标记",
        "价格、标签、评分展示",
        "商品截图预览",
    ], GREEN),
    ("RecommendView.vue", "推荐系统", [
        "四种推荐策略切换",
        "数据积累进度提示",
        "推荐商品评分排序",
        "推荐来源说明",
    ], PURPLE),
    ("NotificationView.vue", "消息推送", [
        "邮箱地址设置",
        "推送开关切换",
        "发送测试邮件",
        "推送历史分页表格",
        "SMTP 管理（管理员）",
    ], ACCENT),
    ("LogsView.vue", "运行日志", [
        "实时任务日志查看",
        "日志过滤搜索",
        "任务状态追踪",
    ], GRAY),
]

for i, (filename, name, features, color) in enumerate(pages):
    col = i % 3
    row = i // 3
    x = Inches(0.3) + Inches(col * 4.3)
    y = Inches(1.6) + Inches(row * 3.0)
    
    card = add_shape(slide, x, y, Inches(4.1), Inches(2.7), fill_color=WHITE, line_color=RGBColor(0xE2, 0xE8, 0xF0))
    add_shape(slide, x, y, Inches(4.1), Inches(0.08), fill_color=color)
    
    add_textbox(slide, x + Inches(0.15), y + Inches(0.15), Inches(3.8), Inches(0.3),
                name, font_size=16, color=DARK, bold=True)
    add_textbox(slide, x + Inches(0.15), y + Inches(0.45), Inches(3.8), Inches(0.25),
                filename, font_size=10, color=color)
    
    tx = slide.shapes.add_textbox(x + Inches(0.15), y + Inches(0.75), Inches(3.8), Inches(1.8))
    tf = tx.text_frame
    tf.word_wrap = True
    for j, feat in enumerate(features):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.text = "• " + feat
        p.font.size = Pt(12)
        p.font.color.rgb = GRAY
        p.font.name = "Microsoft YaHei"
        p.space_before = Pt(3)

# 路由结构
add_textbox(slide, Inches(0.5), Inches(7.1), Inches(12), Inches(0.3),
            "路由：/login → /layout/search | /layout/results | /layout/recommend | /layout/notification | /layout/logs",
            font_size=11, color=GRAY)

add_page_number(slide, 12, TOTAL_PAGES)


# ===================================================================
# 第13页：API 接口设计
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "11  API 接口设计")

add_textbox(slide, Inches(0.5), Inches(1.15), Inches(12), Inches(0.35),
            "RESTful API 设计  |  FastAPI 自动生成 OpenAPI 文档  |  统一 /api 前缀",
            font_size=14, color=GRAY)

# API表格用卡片展示
api_groups = [
    ("认证模块 /api/auth", PRIMARY, [
        ("POST", "/register", "用户注册"),
        ("POST", "/login", "用户登录"),
        ("GET", "/me", "获取用户信息"),
    ]),
    ("搜索模块 /api/search", SECONDARY, [
        ("POST", "/start", "启动搜索任务"),
        ("GET", "/status/{task_id}", "任务状态"),
        ("GET", "/logs/{task_id}", "任务日志"),
        ("GET", "/history", "搜索历史"),
        ("GET", "/keywords", "历史关键词"),
    ]),
    ("商品模块 /api/products", GREEN, [
        ("GET", "/", "商品列表"),
        ("GET", "/recommended", "推荐商品"),
        ("GET", "/{product_id}", "商品详情"),
    ]),
    ("推荐模块 /api/recommendations", PURPLE, [
        ("GET", "/", "获取推荐"),
        ("GET", "/status", "数据积累状态"),
    ]),
    ("邮件模块 /api/email", ACCENT, [
        ("GET", "/settings", "邮箱设置"),
        ("PUT", "/settings", "更新邮箱"),
        ("POST", "/test", "发送测试邮件"),
        ("GET", "/history", "推送历史"),
        ("GET", "/config", "SMTP配置"),
        ("POST", "/config", "更新SMTP"),
    ]),
]

x_positions = [Inches(0.3), Inches(2.9), Inches(5.5), Inches(8.1), Inches(10.7)]
for idx, (group_name, color, apis) in enumerate(api_groups):
    x = x_positions[idx]
    y = Inches(1.6)
    height = Inches(0.5) + Inches(len(apis) * 0.55) + Inches(0.2)
    
    card = add_shape(slide, x, y, Inches(2.4), min(height, Inches(5.5)), fill_color=WHITE, line_color=RGBColor(0xE2, 0xE8, 0xF0))
    add_shape(slide, x, y, Inches(2.4), Inches(0.5), fill_color=color)
    add_textbox(slide, x + Inches(0.05), y + Inches(0.08), Inches(2.3), Inches(0.35),
                group_name, font_size=11, color=WHITE, bold=True)
    
    for j, (method, endpoint, desc) in enumerate(apis):
        ay = y + Inches(0.6) + Inches(j * 0.55)
        # 方法标签颜色
        method_color = {
            "GET": GREEN,
            "POST": PRIMARY,
            "PUT": ACCENT,
        }.get(method, GRAY)
        
        method_shape = add_shape(slide, x + Inches(0.08), ay, Inches(0.55), Inches(0.22), fill_color=method_color)
        add_textbox(slide, x + Inches(0.08), ay + Inches(0.01), Inches(0.55), Inches(0.2),
                    method, font_size=8, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
        add_textbox(slide, x + Inches(0.7), ay, Inches(1.6), Inches(0.22),
                    endpoint, font_size=9, color=DARK, bold=True)
        add_textbox(slide, x + Inches(0.7), ay + Inches(0.22), Inches(1.6), Inches(0.2),
                    desc, font_size=9, color=GRAY)

add_page_number(slide, 13, TOTAL_PAGES)


# ===================================================================
# 第14页：系统工作流程
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "12  系统工作流程")

# 完整流程图（用方框+箭头表示）
steps = [
    ("1", "用户登录", "JWT Token\n认证鉴权", PRIMARY),
    ("2", "输入关键词", "选择平台\n提交搜索", SECONDARY),
    ("3", "自动化搜索", "Playwright\n采集商品", GREEN),
    ("4", "AI 分析", "Qwen-VL\n推荐判断", PURPLE),
    ("5", "标签+评分", "四维标签\n双维评分", ACCENT),
    ("6", "协同过滤", "四层策略\n混合推荐", RED),
    ("7", "结果展示", "商品列表\n推荐排序", PRIMARY),
    ("8", "邮件推送", "HTML邮件\n异步发送", SECONDARY),
]

for i, (num, title, desc, color) in enumerate(steps):
    x = Inches(0.25) + Inches(i * 1.64)
    y = Inches(1.4)
    
    # 步骤方框
    step = add_shape(slide, x, y, Inches(1.45), Inches(2.0), fill_color=WHITE, line_color=color)
    step.line.width = Pt(2)
    
    # 序号圆
    circle = add_shape(slide, x + Inches(0.5), y - Inches(0.2), Inches(0.45), Inches(0.45), fill_color=color, shape_type=MSO_SHAPE.OVAL)
    add_textbox(slide, x + Inches(0.5), y - Inches(0.12), Inches(0.45), Inches(0.35),
                num, font_size=16, color=WHITE, bold=True, alignment=PP_ALIGN.CENTER)
    
    # 标题
    add_textbox(slide, x + Inches(0.05), y + Inches(0.4), Inches(1.35), Inches(0.35),
                title, font_size=14, color=DARK, bold=True, alignment=PP_ALIGN.CENTER)
    
    # 描述
    tx = slide.shapes.add_textbox(x + Inches(0.05), y + Inches(0.85), Inches(1.35), Inches(1.0))
    tf = tx.text_frame
    tf.word_wrap = True
    for j, line in enumerate(desc.split('\n')):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(11)
        p.font.color.rgb = GRAY
        p.font.name = "Microsoft YaHei"
        p.alignment = PP_ALIGN.CENTER
    
    # 箭头
    if i < len(steps) - 1:
        add_textbox(slide, x + Inches(1.4), y + Inches(0.8), Inches(0.3), Inches(0.35),
                    "→", font_size=18, color=GRAY, bold=True, alignment=PP_ALIGN.CENTER)

# 详细数据流描述
add_card(slide, Inches(0.3), Inches(3.8), Inches(6.2), Inches(3.3),
         "数据流详解",
         [
             "1. 前端 POST /api/search/start → 后端创建 task_id",
             "2. 后台线程：Playwright 打开浏览器 → 搜索关键词",
             "3. 采集商品URL列表 → 逐个访问 → 页面截图",
             "4. 截图 Base64 → Qwen-VL-Max → 推荐/不推荐",
             "5. 标题 → Qwen-Plus → 生成标签 JSON",
             "6. 截图 → Qwen-VL-Max → 颜值+素质评分",
             "7. 商品入库 → 触发协同过滤 → 生成推荐列表",
             "8. 检查用户邮箱 → 生成HTML → SMTP发送",
             "9. 前端轮询 status → 显示进度 → 跳转结果页",
         ], icon_color=PRIMARY, content_size=11)

# 关键技术指标
add_card(slide, Inches(6.8), Inches(3.8), Inches(6.2), Inches(3.3),
         "关键技术指标",
         [
             "搜索性能：",
             "  每次搜索分析 3~15 个商品（可配置）",
             "  单商品分析耗时 ~5秒（含AI请求）",
             "",
             "推荐精度：",
             "  混合推荐融合5个维度的加权评分",
             "  数据越多推荐越精准（冷启动阈值机制）",
             "",
             "邮件推送：",
             "  搜索完成后 < 3秒 自动发送",
             "  SSL 加密传输，支持中文编码",
         ], icon_color=SECONDARY, content_size=12)

add_page_number(slide, 14, TOTAL_PAGES)


# ===================================================================
# 第15页：项目亮点与创新
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "13  项目亮点与创新")

highlights = [
    ("全链路 AI 驱动", [
        "视觉模型（Qwen-VL-Max）直接分析商品截图",
        "文本模型（Qwen-Plus）自动生成商品标签",
        "AI 自动评分，无需人工标注",
        "从搜索到推荐，全流程智能化",
    ], PRIMARY),
    ("多层推荐策略", [
        "标签推荐：基于用户偏好的内容过滤",
        "搜索关联：基于行为的协同过滤",
        "系列推荐：领域知识驱动的版本推荐",
        "混合推荐：多维度加权综合排序",
    ], SECONDARY),
    ("反检测自动化", [
        "Playwright 浏览器自动化引擎",
        "隐藏 WebDriver 自动化特征",
        "随机延迟模拟真实用户行为",
        "登录状态持久化免重复登录",
    ], GREEN),
    ("异步无阻塞架构", [
        "FastAPI 原生异步支持",
        "后台任务不阻塞 API 响应",
        "前端轮询实时展示进度",
        "邮件异步发送不影响主流程",
    ], PURPLE),
    ("完整的邮件推送", [
        "搜索完成自动触发邮件推送",
        "专业 HTML 邮件模板",
        "两级配置：管理员+用户",
        "推送历史完整记录",
    ], ACCENT),
    ("前后端分离架构", [
        "FastAPI RESTful API 后端",
        "Vue 3 + TypeScript 前端",
        "JWT 无状态认证",
        "OpenAPI 自动文档生成",
    ], RED),
]

for i, (title, items, color) in enumerate(highlights):
    col = i % 3
    row = i // 3
    x = Inches(0.3) + Inches(col * 4.3)
    y = Inches(1.2) + Inches(row * 3.1)
    
    card = add_shape(slide, x, y, Inches(4.1), Inches(2.8), fill_color=WHITE, line_color=RGBColor(0xE2, 0xE8, 0xF0))
    add_shape(slide, x, y, Inches(0.08), Inches(2.8), fill_color=color)
    
    add_textbox(slide, x + Inches(0.25), y + Inches(0.1), Inches(3.7), Inches(0.35),
                title, font_size=16, color=color, bold=True)
    
    add_shape(slide, x + Inches(0.25), y + Inches(0.5), Inches(3.6), Inches(0.02), fill_color=LIGHT_GRAY)
    
    tx = slide.shapes.add_textbox(x + Inches(0.25), y + Inches(0.6), Inches(3.6), Inches(2.0))
    tf = tx.text_frame
    tf.word_wrap = True
    for j, item in enumerate(items):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.text = "• " + item
        p.font.size = Pt(12)
        p.font.color.rgb = DARK
        p.font.name = "Microsoft YaHei"
        p.space_before = Pt(5)
        p.space_after = Pt(2)

add_page_number(slide, 15, TOTAL_PAGES)


# ===================================================================
# 第16页：总结与展望
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)
add_top_bar(slide, "14  总结与展望")

# 系统总结
add_card(slide, Inches(0.5), Inches(1.3), Inches(6.0), Inches(3.0),
         "系统总结",
         [
             "本系统成功构建了一个 AI 驱动的高达模型智能搜索",
             "推荐平台，实现了从搜索到推荐到推送的完整闭环：",
             "",
             "  - 自动化搜索：Playwright 替代人工浏览",
             "  - AI 分析：视觉模型自动评估商品品质",
             "  - 智能推荐：四层协同过滤精准匹配偏好",
             "  - 消息推送：搜索完成即时邮件通知",
             "  - 用户管理：完整的认证与权限体系",
             "",
             "技术栈：FastAPI + Vue 3 + SQLite + Playwright + AI",
         ], icon_color=PRIMARY, content_size=12)

# 未来规划
add_card(slide, Inches(6.9), Inches(1.3), Inches(6.0), Inches(3.0),
         "未来展望",
         [
             "功能增强方向：",
             "  - 支持更多平台（京东、得物等）",
             "  - 加入价格趋势分析和监控",
             "  - 实现用户间社区互动功能",
             "  - 添加收藏夹和比价功能",
             "",
             "技术优化方向：",
             "  - 数据库升级为 PostgreSQL/MySQL",
             "  - 引入 Redis 缓存提升性能",
             "  - 支持 Docker 容器化部署",
             "  - 增加单元测试和集成测试覆盖率",
         ], icon_color=GREEN, content_size=12)

# 技术统计
stats = [
    ("6", "数据表", PRIMARY),
    ("20+", "API 接口", SECONDARY),
    ("6", "前端页面", GREEN),
    ("5", "核心模块", PURPLE),
    ("4", "推荐策略", ACCENT),
    ("3", "AI 功能", RED),
]

for i, (num, label, color) in enumerate(stats):
    x = Inches(0.3) + Inches(i * 2.16)
    y = Inches(4.6)
    
    card = add_shape(slide, x, y, Inches(2.0), Inches(2.4), fill_color=LIGHT_GRAY)
    add_textbox(slide, x, y + Inches(0.3), Inches(2.0), Inches(0.8),
                num, font_size=42, color=color, bold=True, alignment=PP_ALIGN.CENTER)
    add_textbox(slide, x, y + Inches(1.2), Inches(2.0), Inches(0.4),
                label, font_size=16, color=DARK, bold=True, alignment=PP_ALIGN.CENTER)

add_page_number(slide, 16, TOTAL_PAGES)


# ===================================================================
# 第17页：感谢页
# ===================================================================
slide = prs.slides.add_slide(prs.slide_layouts[6])
add_background(slide, WHITE)

# 装饰条
add_shape(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.08), fill_color=PRIMARY)
add_shape(slide, Inches(0), Inches(7.42), Inches(13.333), Inches(0.08), fill_color=PRIMARY)

# 左侧蓝色块
add_shape(slide, Inches(0), Inches(0.08), Inches(0.5), Inches(7.34), fill_color=PRIMARY)

# 中心内容
add_textbox(slide, Inches(0), Inches(2.2), Inches(13.333), Inches(0.8),
            "谢谢观看", font_size=48, color=DARK, bold=True, alignment=PP_ALIGN.CENTER)

add_textbox(slide, Inches(0), Inches(3.2), Inches(13.333), Inches(0.5),
            "Thank You", font_size=28, color=GRAY, alignment=PP_ALIGN.CENTER)

add_shape(slide, Inches(5.8), Inches(4.0), Inches(1.7), Inches(0.04), fill_color=ACCENT)

add_textbox(slide, Inches(0), Inches(4.5), Inches(13.333), Inches(0.4),
            "高达模型智能搜索推荐系统", font_size=18, color=PRIMARY, bold=True, alignment=PP_ALIGN.CENTER)

add_textbox(slide, Inches(0), Inches(5.0), Inches(13.333), Inches(0.4),
            "FastAPI + Vue 3 + TypeScript + SQLite + Playwright + AI", font_size=14, color=GRAY, alignment=PP_ALIGN.CENTER)


# ===================================================================
# 保存文件
# ===================================================================
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "高达模型智能搜索推荐系统.pptx")
prs.save(output_path)
print(f"PPT 已成功生成：{output_path}")
print(f"共 {len(prs.slides)} 页幻灯片")
