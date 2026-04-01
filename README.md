# 高达模型搜索推荐系统

![高达模型搜索推荐系统](https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=Gundam%20model%20search%20recommendation%20system%20dashboard%20with%20AI%20analysis%20interface&image_size=landscape_16_9)

## 项目简介

高达模型搜索推荐系统是一个专为高达模型爱好者设计的智能搜索工具，结合了自动化网页搜索、AI视觉分析和智能推荐算法，帮助用户快速找到心仪的高达模型商品。

## 项目特色

- **双平台搜索**：支持闲鱼（二手）和淘宝（全新）两个平台的商品搜索
- **AI视觉分析**：利用阿里云百炼AI模型分析商品截图，判断是否值得购买
- **智能标签系统**：自动识别高达模型的系列、机体、类型和等级
- **多维度评分**：对模型进行颜值和素质的专业评分（0-5分）
- **协同过滤推荐**：基于用户搜索历史和商品标签的智能推荐
- **人类行为模拟**：模拟真实用户的浏览和操作行为，避免被平台检测
- **数据持久化**：使用SQLite存储用户数据、商品信息和推荐记录
- **邮件通知**：支持搜索结果邮件推送（可选功能）

## 主要功能

1. **商品搜索与分析**
   - 自动打开浏览器访问闲鱼/淘宝
   - 模拟人类行为进行搜索
   - 截图并分析商品信息
   - AI判断是否值得购买



   <img width="1859" height="906" alt="5740017b746a3da246b8e0e70deb134" src="https://github.com/user-attachments/assets/c14713de-f1bb-4e2c-8496-40b726388e8c" />


1. **智能推荐系统**
   - 动漫渊源推荐：基于同系列/同作品模型推荐
   - 搜索关联推荐：基于其他用户的搜索行为推荐
   - 系列推荐：基于同机体其他系列版本推荐
   - 综合推荐：混合多种算法的智能推荐
  
     <img width="1573" height="898" alt="d19d7280e5358b8c6aa8e67c6e129a8" src="https://github.com/user-attachments/assets/733b8cc7-23fc-420f-8dc8-efd4ffcfd8fe" />


2. **数据管理**
   - 搜索历史记录
   - 推荐商品管理
   - 用户数据管理
  

3. **后台管理**
   - 管理员账号创建
   - 邮件配置管理
   - 搜索任务监控
  
   

## 技术栈

- **前端**：Vue 3 + TypeScript + Vite
- **后端**：Python + FastAPI
- **浏览器自动化**：Playwright
- **AI服务**：阿里云百炼（兼容OpenAI API）
- **数据存储**：SQLite
- **其他**：Pydantic（数据验证）、JWT（认证）

## 安装说明

### 1. 克隆项目

```bash
git clone https://github.com/yourusername/gundam-search-recommendation.git
cd gundam-search-recommendation
```

### 2. 安装依赖

```bash
# 安装Python依赖
pip install -r requirements.txt

# 安装Playwright浏览器
time playwright install

# 安装前端依赖（可选，仅用于Web界面）
cd frontend
npm install
```

### 3. 配置API Key

编辑 `config.py` 文件，设置阿里云百炼API Key：

```python
# 阿里云百炼平台 API Key
OPENAI_API_KEY = "your-api-key-here"
```

### 4. 创建管理员账号（可选）

```bash
python create_admin.py
# 或指定自定义账号
python create_admin.py your-username your-password
```

## 使用方法

### 命令行模式

```bash
python main.py
```

### Web界面模式

1. 启动后端服务：

```bash
cd backend
uvicorn app.main:app --reload
```

2. 启动前端开发服务器：

```bash
cd frontend
npm run dev
```

3. 访问 `http://localhost:5173` 打开Web界面

## 项目结构

```
gundam-search-recommendation/
├── core/                # 核心服务模块
│   ├── ai_service.py    # AI服务（商品分析、标签生成、评分）
│   ├── storage_service.py  # 数据存储服务
│   └── browser_service.py  # 浏览器自动化服务
├── platforms/           # 平台实现
│   ├── xianyu_platform.py  # 闲鱼平台
│   └── taobao_platform.py  # 淘宝平台
├── recommendation/      # 推荐系统
│   ├── collaborative_filter.py  # 协同过滤算法
│   ├── tagging_engine.py  # 标签生成引擎
│   └── scoring_engine.py  # 评分引擎
├── backend/             # Web后端
│   └── app/             # FastAPI应用
├── frontend/            # Web前端
│   └── src/             # Vue源码
├── data/                # 数据目录
│   ├── database.db      # SQLite数据库
│   └── screenshots/     # 商品截图
├── config.py            # 全局配置
├── main.py              # 命令行入口
└── requirements.txt     # Python依赖
```

## 配置说明

主要配置项位于 `config.py` 文件：

- `MAX_PRODUCTS`：每次搜索最多分析的商品数量（建议5-15个）
- `OPENAI_API_KEY`：阿里云百炼API Key
- `AI_MODEL`：视觉模型（默认 qwen-vl-max）
- `DELAY_CONFIG`：防检测延迟配置
- `PROMPT_XIANYU`：闲鱼分析提示词
- `PROMPT_TAOBAO`：淘宝分析提示词

## 许可证

MIT License

## 注意事项

1. 本项目仅用于学习和研究目的
2. 请遵守各平台的使用规则，不要过度频繁搜索
3. AI分析结果仅供参考，最终购买决策请自行判断
4. 邮件通知功能需要配置有效的SMTP服务器

---

**享受智能高达模型搜索的乐趣！** 🤖🤖
