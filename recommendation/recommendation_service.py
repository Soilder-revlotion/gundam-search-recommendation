"""
推荐服务入口
协调标签生成、评分、协同过滤等模块
"""
from core.ai_service import AIService
from core.storage_service import StorageService
from recommendation.tagging_engine import TaggingEngine
from recommendation.scoring_engine import ScoringEngine
from recommendation.collaborative_filter import CollaborativeFilter
from models.data_models import Product


class RecommendationService:
    def __init__(self, ai_service, storage_service):
        self.ai_service = ai_service
        self.storage = storage_service
        self.tagging_engine = TaggingEngine(ai_service, storage_service)
        self.scoring_engine = ScoringEngine(ai_service, storage_service)
        self.collaborative_filter = CollaborativeFilter(storage_service)

    def process_new_product(self, product_id, title, screenshot_path=None, keyword=""):
        """处理新入库的推荐商品：打标签 + 评分"""
        # 打标签（用关键词+标题一起提供给AI）
        tags = self.tagging_engine.generate_and_save_tags(product_id, title, keyword)

        # 评分（如果有截图）
        scores = {}
        if screenshot_path:
            scores = self.scoring_engine.score_and_save(product_id, screenshot_path)

        return tags, scores

    def get_recommendations(self, user_id, strategy="hybrid"):
        """获取推荐结果"""
        if strategy == "tags":
            results = self.collaborative_filter.recommend_by_tags(user_id)
        elif strategy == "search":
            results = self.collaborative_filter.recommend_by_search_history(user_id)
        elif strategy == "series":
            results = self.collaborative_filter.recommend_by_series(user_id)
        elif strategy == "hybrid":
            results = self.collaborative_filter.recommend_hybrid(user_id)
        else:
            print(f"未知推荐策略: {strategy}")
            results = []
        return results

    def display_data_status(self, user_id):
        """显示数据积累状态"""
        status = self.collaborative_filter.get_data_status(user_id)
        
        print("\n" + "="*50)
        print("        数据积累状态")
        print("="*50)
        
        # 用户商品数
        user_icon = "✓" if status["tags_ready"] else "✗"
        print(f"\n[{user_icon}] 您的推荐商品: {status['user_products']}/{status['user_products_needed']}")
        if not status["tags_ready"]:
            need = status["user_products_needed"] - status["user_products"]
            print(f"    → 还需搜索 {need} 次才能启用【标签推荐】和【系列推荐】")
        
        # 总用户数
        users_icon = "✓" if status["search_ready"] else "✗"
        print(f"\n[{users_icon}] 系统用户数: {status['total_users']}/{status['total_users_needed']}")
        if not status["search_ready"]:
            need = status["total_users_needed"] - status["total_users"]
            print(f"    → 还需 {need} 个用户才能启用【搜索关联推荐】")
        
        # 总商品数
        products_icon = "✓" if status["hybrid_ready"] else "✗"
        print(f"\n[{products_icon}] 数据库商品: {status['total_products']}/{status['total_products_needed']}")
        if not status["hybrid_ready"]:
            need = status["total_products_needed"] - status["total_products"]
            print(f"    → 还需 {need} 个商品才能启用【混合推荐】")
        
        print("\n" + "-"*50)
        print("【建议】多搜索几次不同关键词，系统会自动积累数据")
        print("="*50)
        
        return status

    @staticmethod
    def display_recommendations(results, strategy_name=""):
        """格式化显示推荐结果"""
        if not results:
            print("\n暂无推荐结果（需要先搜索积累数据）")
            return

        title = f"  {strategy_name}推荐结果  " if strategy_name else "  推荐结果  "
        print(f"\n{'='*50}")
        print(title)
        print(f"{'='*50}")

        for i, result in enumerate(results, 1):
            p = result.product
            grade_str = f"[{p.tags_grade}]" if p.tags_grade else ""
            model_str = p.tags_model if p.tags_model else ""
            series_str = f"({p.tags_series})" if p.tags_series else ""
            title_str = p.title[:40] if p.title else "未知商品"

            print(f"\n{i}. {grade_str} {model_str} {series_str}")
            print(f"   标题: {title_str}")
            print(f"   平台: {p.platform} | 颜值: {p.appearance_score}/5 | 素质: {p.quality_score}/5")
            print(f"   综合得分: {result.score:.2f}")
            print(f"   推荐理由: {result.explanation}")
            print(f"   链接: {p.url}")
            print(f"   {'─'*46}")

        print(f"\n共 {len(results)} 个推荐商品")
        print(f"{'='*50}")
