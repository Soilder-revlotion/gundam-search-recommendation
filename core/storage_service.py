"""
数据存储服务模块
使用SQLite管理用户、商品、搜索记录和推荐数据
"""
import os
import sqlite3
from datetime import datetime

from config import DATABASE_PATH, DATA_DIR
from models.data_models import Product, User, SearchRecord, Recommendation


class StorageService:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self.db_path = DATABASE_PATH
        self.conn = None
        self._connect()
        self._init_db()

    def _connect(self):
        """连接数据库"""
        # check_same_thread=False 允许跨线程使用（FastAPI后台任务需要）
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")

    def _init_db(self):
        """初始化数据库表"""
        cursor = self.conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT DEFAULT '',
                role TEXT DEFAULT 'user',
                created_at TEXT DEFAULT (datetime('now', 'localtime'))
            )
        """)

        # 为旧数据库添加新列（如果不存在）
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN password_hash TEXT DEFAULT ''")
        except sqlite3.OperationalError:
            pass  # 列已存在
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'")
        except sqlite3.OperationalError:
            pass  # 列已存在
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN email TEXT DEFAULT ''")
        except sqlite3.OperationalError:
            pass  # 列已存在
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN email_enabled INTEGER DEFAULT 0")
        except sqlite3.OperationalError:
            pass  # 列已存在

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                product_id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                platform TEXT NOT NULL,
                title TEXT DEFAULT '',
                price REAL DEFAULT 0,
                tags_series TEXT DEFAULT '',
                tags_model TEXT DEFAULT '',
                tags_type TEXT DEFAULT '',
                tags_grade TEXT DEFAULT '',
                appearance_score REAL DEFAULT 0,
                quality_score REAL DEFAULT 0,
                image_path TEXT DEFAULT '',
                created_at TEXT DEFAULT (datetime('now', 'localtime'))
            )
        """)

        # 为旧products表添加image_path列（如果不存在）
        try:
            cursor.execute("ALTER TABLE products ADD COLUMN image_path TEXT DEFAULT ''")
        except sqlite3.OperationalError:
            pass  # 列已存在

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS search_records (
                record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                keyword TEXT NOT NULL,
                platform TEXT NOT NULL,
                searched_at TEXT DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS recommendations (
                recommendation_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                is_recommended INTEGER NOT NULL,
                reason TEXT DEFAULT '',
                task_id TEXT DEFAULT '',
                created_at TEXT DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (user_id) REFERENCES users(user_id),
                FOREIGN KEY (product_id) REFERENCES products(product_id)
            )
        """)

        # 为旧recommendations表添加task_id列（如果不存在）
        try:
            cursor.execute("ALTER TABLE recommendations ADD COLUMN task_id TEXT DEFAULT ''")
        except sqlite3.OperationalError:
            pass  # 列已存在

        # 搜索任务表（新增）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS search_tasks (
                task_id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                keyword TEXT NOT NULL,
                platform TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                progress INTEGER DEFAULT 0,
                total_products INTEGER DEFAULT 0,
                analyzed_count INTEGER DEFAULT 0,
                recommended_count INTEGER DEFAULT 0,
                created_at TEXT DEFAULT (datetime('now', 'localtime')),
                updated_at TEXT DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)

        # 邮件推送记录表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS email_notifications (
                notification_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                task_id TEXT,
                keyword TEXT,
                platform TEXT,
                recommended_count INTEGER DEFAULT 0,
                product_urls TEXT DEFAULT '[]',
                email_to TEXT,
                status TEXT DEFAULT 'pending',
                error_message TEXT DEFAULT '',
                sent_at TEXT,
                created_at TEXT DEFAULT (datetime('now', 'localtime')),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)

        # 邮件配置表（存储SMTP配置）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS email_config (
                config_id INTEGER PRIMARY KEY AUTOINCREMENT,
                smtp_host TEXT DEFAULT 'smtp.qq.com',
                smtp_port INTEGER DEFAULT 465,
                sender_email TEXT DEFAULT '',
                sender_password TEXT DEFAULT '',
                sender_name TEXT DEFAULT '高达模型搜索系统',
                is_active INTEGER DEFAULT 1,
                updated_at TEXT DEFAULT (datetime('now', 'localtime'))
            )
        """)

        # 索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_products_tags
            ON products(tags_series, tags_model, tags_grade)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_search_user
            ON search_records(user_id, keyword)
        """)

        self.conn.commit()

    # ==================== 用户操作 ====================

    def get_or_create_user(self, username):
        """获取或创建用户，返回user_id"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT user_id FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        if row:
            return row["user_id"]
        cursor.execute("INSERT INTO users (username) VALUES (?)", (username,))
        self.conn.commit()
        return cursor.lastrowid

    def get_user(self, user_id):
        """获取用户信息"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        if row:
            return User(username=row["username"], user_id=row["user_id"], created_at=row["created_at"])
        return None

    def get_all_users(self):
        """获取所有用户列表"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users")
        return [
            User(username=row["username"], user_id=row["user_id"], created_at=row["created_at"])
            for row in cursor.fetchall()
        ]

    def get_user_by_username(self, username):
        """根据用户名获取用户（包含密码哈希）"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        if row:
            return {
                "user_id": row["user_id"],
                "username": row["username"],
                "password_hash": row["password_hash"] if "password_hash" in row.keys() else "",
                "role": row["role"] if "role" in row.keys() else "user",
                "created_at": row["created_at"],
            }
        return None

    def create_user_with_password(self, username, password_hash, role="user"):
        """创建带密码的用户"""
        cursor = self.conn.cursor()
        # 检查是否存在
        cursor.execute("SELECT user_id FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        if row:
            # 更新密码
            cursor.execute(
                "UPDATE users SET password_hash = ?, role = ? WHERE user_id = ?",
                (password_hash, role, row["user_id"])
            )
            self.conn.commit()
            return row["user_id"]
        # 创建新用户
        cursor.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, password_hash, role)
        )
        self.conn.commit()
        return cursor.lastrowid

    # ==================== 搜索任务操作 ====================

    def create_search_task(self, task_id, user_id, keyword, platform):
        """创建搜索任务"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO search_tasks (task_id, user_id, keyword, platform)
            VALUES (?, ?, ?, ?)
        """, (task_id, user_id, keyword, platform))
        self.conn.commit()
        return task_id

    def update_search_task(self, task_id, status=None, progress=None, total_products=None,
                           analyzed_count=None, recommended_count=None):
        """更新搜索任务状态"""
        cursor = self.conn.cursor()
        updates = ["updated_at = datetime('now', 'localtime')"]
        params = []
        
        if status is not None:
            updates.append("status = ?")
            params.append(status)
        if progress is not None:
            updates.append("progress = ?")
            params.append(progress)
        if total_products is not None:
            updates.append("total_products = ?")
            params.append(total_products)
        if analyzed_count is not None:
            updates.append("analyzed_count = ?")
            params.append(analyzed_count)
        if recommended_count is not None:
            updates.append("recommended_count = ?")
            params.append(recommended_count)
        
        params.append(task_id)
        cursor.execute(f"UPDATE search_tasks SET {', '.join(updates)} WHERE task_id = ?", params)
        self.conn.commit()

    def get_search_task(self, task_id):
        """获取搜索任务"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM search_tasks WHERE task_id = ?", (task_id,))
        row = cursor.fetchone()
        if row:
            return {
                "task_id": row["task_id"],
                "user_id": row["user_id"],
                "keyword": row["keyword"],
                "platform": row["platform"],
                "status": row["status"],
                "progress": row["progress"],
                "total_products": row["total_products"],
                "analyzed_count": row["analyzed_count"],
                "recommended_count": row["recommended_count"],
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
            }
        return None

    def get_user_search_tasks(self, user_id, limit=20):
        """获取用户的搜索任务列表"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM search_tasks WHERE user_id = ?
            ORDER BY created_at DESC LIMIT ?
        """, (user_id, limit))
        return [
            {
                "task_id": row["task_id"],
                "keyword": row["keyword"],
                "platform": row["platform"],
                "status": row["status"],
                "progress": row["progress"],
                "total_products": row["total_products"],
                "analyzed_count": row["analyzed_count"],
                "recommended_count": row["recommended_count"],
                "created_at": row["created_at"],
            }
            for row in cursor.fetchall()
        ]

    def get_products_with_recommendations(self, user_id, limit=50, offset=0):
        """获取用户的商品及推荐信息"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT p.*, r.is_recommended, r.reason
            FROM products p
            JOIN recommendations r ON p.product_id = r.product_id
            WHERE r.user_id = ?
            ORDER BY r.created_at DESC
            LIMIT ? OFFSET ?
        """, (user_id, limit, offset))
        results = []
        for row in cursor.fetchall():
            product = self._row_to_product(row)
            results.append({
                "product": product,
                "is_recommended": bool(row["is_recommended"]),
                "reason": row["reason"],
            })
        return results

    # ==================== 商品操作 ====================

    def save_product(self, product, image_path=""):
        """保存商品，如果URL已存在则更新，返回product_id"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT product_id FROM products WHERE url = ?", (product.url,))
        row = cursor.fetchone()
        if row:
            cursor.execute("""
                UPDATE products SET title=?, price=?, tags_series=?, tags_model=?,
                tags_type=?, tags_grade=?, appearance_score=?, quality_score=?, image_path=?
                WHERE product_id=?
            """, (product.title, product.price, product.tags_series, product.tags_model,
                  product.tags_type, product.tags_grade, product.appearance_score,
                  product.quality_score, image_path or "", row["product_id"]))
            self.conn.commit()
            return row["product_id"]
        else:
            cursor.execute("""
                INSERT INTO products (url, platform, title, price, tags_series,
                tags_model, tags_type, tags_grade, appearance_score, quality_score, image_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (product.url, product.platform, product.title, product.price,
                  product.tags_series, product.tags_model, product.tags_type,
                  product.tags_grade, product.appearance_score, product.quality_score, image_path or ""))
            self.conn.commit()
            return cursor.lastrowid

    def update_product_tags(self, product_id, tags):
        """更新商品标签"""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE products SET tags_series=?, tags_model=?, tags_type=?, tags_grade=?
            WHERE product_id=?
        """, (tags.get("series", ""), tags.get("model", ""),
              tags.get("type", ""), tags.get("grade", ""), product_id))
        self.conn.commit()

    def update_product_scores(self, product_id, appearance, quality):
        """更新商品评分"""
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE products SET appearance_score=?, quality_score=?
            WHERE product_id=?
        """, (appearance, quality, product_id))
        self.conn.commit()

    def get_product_by_id(self, product_id):
        """根据ID获取商品"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products WHERE product_id = ?", (product_id,))
        return self._row_to_product(cursor.fetchone())

    def get_products_by_tags(self, series=None, model=None, grade=None, exclude_id=None):
        """根据标签查询商品"""
        conditions = []
        params = []
        if series:
            conditions.append("tags_series = ?")
            params.append(series)
        if model:
            conditions.append("tags_model = ?")
            params.append(model)
        if grade:
            conditions.append("tags_grade = ?")
            params.append(grade)
        if exclude_id:
            conditions.append("product_id != ?")
            params.append(exclude_id)

        where = " AND ".join(conditions) if conditions else "1=1"
        cursor = self.conn.cursor()
        cursor.execute(f"SELECT * FROM products WHERE {where}", params)
        return [self._row_to_product(row) for row in cursor.fetchall()]

    def get_all_products(self):
        """获取所有商品"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM products")
        return [self._row_to_product(row) for row in cursor.fetchall()]

    def get_untagged_products(self):
        """获取所有无标签但有标题的商品"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM products
            WHERE (tags_series = '' OR tags_series = '未知')
              AND (tags_model = '' OR tags_model = '未知')
        """)
        return [self._row_to_product(row) for row in cursor.fetchall()]

    def get_product_keyword(self, product_id):
        """通过推荐记录和搜索任务关联，获取商品对应的搜索关键词"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT st.keyword FROM recommendations r
            JOIN search_tasks st ON r.task_id = st.task_id
            WHERE r.product_id = ? AND st.keyword != ''
            LIMIT 1
        """, (product_id,))
        row = cursor.fetchone()
        return row["keyword"] if row else ""

    def get_tagged_product_count(self):
        """获取有标签的商品数量"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) as count FROM products
            WHERE tags_series != '' OR tags_model != ''
        """)
        row = cursor.fetchone()
        return row["count"] if row else 0

    # ==================== 搜索记录操作 ====================

    def save_search_record(self, user_id, keyword, platform):
        """保存搜索记录"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO search_records (user_id, keyword, platform)
            VALUES (?, ?, ?)
        """, (user_id, keyword, platform))
        self.conn.commit()

    def get_user_search_history(self, user_id, limit=50):
        """获取用户搜索历史"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM search_records WHERE user_id = ?
            ORDER BY searched_at DESC LIMIT ?
        """, (user_id, limit))
        return [
            SearchRecord(
                record_id=row["record_id"],
                user_id=row["user_id"],
                keyword=row["keyword"],
                platform=row["platform"],
                searched_at=row["searched_at"],
            )
            for row in cursor.fetchall()
        ]

    def get_all_search_records(self):
        """获取所有用户的搜索记录（协同过滤用）"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM search_records ORDER BY user_id, searched_at")
        return [
            SearchRecord(
                record_id=row["record_id"],
                user_id=row["user_id"],
                keyword=row["keyword"],
                platform=row["platform"],
                searched_at=row["searched_at"],
            )
            for row in cursor.fetchall()
        ]

    def get_user_search_keywords(self, user_id):
        """获取用户搜索过的所有不重复关键词"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT DISTINCT keyword FROM search_records WHERE user_id = ?
        """, (user_id,))
        return [row["keyword"] for row in cursor.fetchall()]

    def get_products_by_search_keyword(self, keyword):
        """通过搜索关键词查找关联商品（经由 search_tasks → recommendations → products）"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT DISTINCT p.* FROM products p
            JOIN recommendations r ON p.product_id = r.product_id
            JOIN search_tasks st ON r.task_id = st.task_id
            WHERE st.keyword = ?
        """, (keyword,))
        return [self._row_to_product(row) for row in cursor.fetchall()]

    # ==================== 推荐记录操作 ====================

    def save_recommendation(self, user_id, product_id, is_recommended, reason="", task_id=""):
        """保存推荐记录"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO recommendations (user_id, product_id, is_recommended, reason, task_id)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, product_id, 1 if is_recommended else 0, reason, task_id))
        self.conn.commit()

    def get_user_recommended_products(self, user_id):
        """获取用户被推荐的商品"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT p.* FROM products p
            JOIN recommendations r ON p.product_id = r.product_id
            WHERE r.user_id = ? AND r.is_recommended = 1
            ORDER BY r.created_at DESC
        """, (user_id,))
        return [self._row_to_product(row) for row in cursor.fetchall()]

    # ==================== 邮件设置操作 ====================

    def get_user_email_settings(self, user_id):
        """获取用户邮箱设置"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT email, email_enabled FROM users WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        if row:
            return {
                "email": row["email"] if "email" in row.keys() else "",
                "email_enabled": bool(row["email_enabled"]) if "email_enabled" in row.keys() else False,
            }
        return {"email": "", "email_enabled": False}

    def update_user_email_settings(self, user_id, email, enabled):
        """更新用户邮箱设置"""
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE users SET email = ?, email_enabled = ? WHERE user_id = ?",
            (email, 1 if enabled else 0, user_id)
        )
        self.conn.commit()
        return cursor.rowcount > 0

    # ==================== 邮件推送记录操作 ====================

    def save_email_notification(self, user_id, task_id, keyword, platform, 
                                 recommended_count, product_urls, email_to, status="pending"):
        """保存邮件推送记录"""
        import json
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO email_notifications 
            (user_id, task_id, keyword, platform, recommended_count, product_urls, email_to, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, task_id, keyword, platform, recommended_count, 
              json.dumps(product_urls), email_to, status))
        self.conn.commit()
        return cursor.lastrowid

    def update_notification_status(self, notification_id, status, error_message=""):
        """更新推送状态"""
        cursor = self.conn.cursor()
        sent_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S") if status == "sent" else None
        cursor.execute("""
            UPDATE email_notifications 
            SET status = ?, error_message = ?, sent_at = ?
            WHERE notification_id = ?
        """, (status, error_message, sent_at, notification_id))
        self.conn.commit()

    def get_user_email_history(self, user_id, limit=20, offset=0):
        """获取用户邮件推送历史"""
        import json
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT * FROM email_notifications 
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        """, (user_id, limit, offset))
        results = []
        for row in cursor.fetchall():
            results.append({
                "notification_id": row["notification_id"],
                "task_id": row["task_id"],
                "keyword": row["keyword"],
                "platform": row["platform"],
                "recommended_count": row["recommended_count"],
                "product_urls": json.loads(row["product_urls"]) if row["product_urls"] else [],
                "email_to": row["email_to"],
                "status": row["status"],
                "error_message": row["error_message"],
                "sent_at": row["sent_at"],
                "created_at": row["created_at"],
            })
        return results

    def get_email_history_count(self, user_id):
        """获取用户邮件推送历史总数"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT COUNT(*) as count FROM email_notifications WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        return row["count"] if row else 0

    # ==================== 邮件配置操作 ====================

    def get_email_config(self):
        """获取邮件配置"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM email_config WHERE is_active = 1 LIMIT 1")
        row = cursor.fetchone()
        if row:
            return {
                "config_id": row["config_id"],
                "smtp_host": row["smtp_host"],
                "smtp_port": row["smtp_port"],
                "sender_email": row["sender_email"],
                "sender_password": row["sender_password"],
                "sender_name": row["sender_name"],
                "is_active": bool(row["is_active"]),
            }
        return None

    def save_email_config(self, smtp_host, smtp_port, sender_email, sender_password, sender_name):
        """保存或更新邮件配置"""
        cursor = self.conn.cursor()
        # 先检查是否已有配置
        cursor.execute("SELECT config_id FROM email_config LIMIT 1")
        row = cursor.fetchone()
        if row:
            cursor.execute("""
                UPDATE email_config SET 
                smtp_host = ?, smtp_port = ?, sender_email = ?, 
                sender_password = ?, sender_name = ?, 
                updated_at = datetime('now', 'localtime')
                WHERE config_id = ?
            """, (smtp_host, smtp_port, sender_email, sender_password, sender_name, row["config_id"]))
        else:
            cursor.execute("""
                INSERT INTO email_config 
                (smtp_host, smtp_port, sender_email, sender_password, sender_name)
                VALUES (?, ?, ?, ?, ?)
            """, (smtp_host, smtp_port, sender_email, sender_password, sender_name))
        self.conn.commit()
        return True

    def get_task_recommended_products(self, task_id):
        """获取某个搜索任务的推荐商品列表"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT p.url, p.title, p.price, p.tags_grade, p.platform
            FROM products p
            JOIN recommendations r ON p.product_id = r.product_id
            WHERE r.task_id = ? AND r.is_recommended = 1
            ORDER BY r.created_at DESC
        """, (task_id,))
        return [
            {
                "url": row["url"],
                "title": row["title"],
                "price": row["price"],
                "tags_grade": row["tags_grade"],
                "platform": row["platform"],
            }
            for row in cursor.fetchall()
        ]

    # ==================== 工具方法 ====================

    @staticmethod
    def _row_to_product(row):
        """将数据库行转换为Product对象"""
        if not row:
            return None
        product = Product(
            product_id=row["product_id"],
            url=row["url"],
            platform=row["platform"],
            title=row["title"],
            price=row["price"],
            tags_series=row["tags_series"],
            tags_model=row["tags_model"],
            tags_type=row["tags_type"],
            tags_grade=row["tags_grade"],
            appearance_score=row["appearance_score"],
            quality_score=row["quality_score"],
            created_at=row["created_at"],
        )
        # 添加 image_path 属性（兼容旧数据）
        if "image_path" in row.keys():
            product.image_path = row["image_path"]
        else:
            product.image_path = ""
        return product

    def close(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None
