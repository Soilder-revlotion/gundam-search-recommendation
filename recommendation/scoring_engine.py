"""
评分引擎
使用AI对高达模型进行颜值和素质评分
"""
from core.ai_service import AIService
from core.storage_service import StorageService


class ScoringEngine:
    def __init__(self, ai_service, storage_service):
        self.ai_service = ai_service
        self.storage_service = storage_service

    def score_and_save(self, product_id, screenshot_path):
        """对商品进行评分并保存到数据库"""
        print(f"  正在评分...")
        scores = self.ai_service.rate_product(screenshot_path)

        appearance = scores.get("appearance", 0.0)
        quality = scores.get("quality", 0.0)

        if appearance > 0 or quality > 0:
            self.storage_service.update_product_scores(product_id, appearance, quality)
            print(f"  评分: 颜值 {appearance}/5, 素质 {quality}/5")
        else:
            print("  评分失败")

        return scores
