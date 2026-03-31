"""
标签生成引擎
使用AI为高达模型商品打标签（动漫渊源、机体系列、类型、等级）
"""
from core.ai_service import AIService
from core.storage_service import StorageService


class TaggingEngine:
    def __init__(self, ai_service, storage_service):
        self.ai_service = ai_service
        self.storage_service = storage_service

    def generate_and_save_tags(self, product_id, title, keyword=""):
        """为商品生成标签并保存到数据库"""
        info = title if title else ""
        if keyword:
            info = f"{keyword} {info}".strip()

        if not info:
            print("  标签生成跳过：无商品信息")
            return {}

        print(f"  正在生成标签...")
        tags = self.ai_service.generate_tags(title, keyword)

        # 过滤掉"未知"等无效值
        if tags:
            invalid = {"未知", "unknown", "无", ""}
            tags = {k: ("" if v.strip() in invalid else v) for k, v in tags.items()}

        if tags and any(tags.values()):
            self.storage_service.update_product_tags(product_id, tags)
            series = tags.get("series", "")
            model = tags.get("model", "")
            grade = tags.get("grade", "")
            print(f"  标签: {series or '-'} / {model or '-'} / {grade or '-'}")
        else:
            print("  标签生成失败（信息不足）")

        return tags
