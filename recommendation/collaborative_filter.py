"""
协同过滤引擎
实现四种推荐策略：动漫渊源、搜索关联、系列过滤、混合推荐
"""
import math
from collections import defaultdict

from config import GUNDAM_GRADES, RECOMMEND_THRESHOLDS
from core.storage_service import StorageService
from models.data_models import Product, RecommendationResult
from recommendation.keyword_utils import keyword_to_pinyin_key, build_pinyin_groups


class CollaborativeFilter:
    def __init__(self, storage_service):
        self.storage = storage_service

    def get_data_status(self, user_id):
        """获取当前数据积累状态，用于显示进度"""
        user_products = self.storage.get_user_recommended_products(user_id)
        all_products = self.storage.get_all_products()
        all_users = self.storage.get_all_users()
        tagged_count = self.storage.get_tagged_product_count()
        
        thresholds = RECOMMEND_THRESHOLDS
        status = {
            "user_products": len(user_products),
            "user_products_needed": thresholds["min_user_products"],
            "total_products": len(all_products),
            "total_products_needed": thresholds["min_total_products"],
            "total_users": len(all_users),
            "total_users_needed": thresholds["min_total_users"],
            "tagged_products": tagged_count,
            "untagged_products": len(all_products) - tagged_count,
        }
        
        # 计算各策略是否可用
        status["tags_ready"] = status["user_products"] >= status["user_products_needed"]
        status["search_ready"] = status["total_users"] >= status["total_users_needed"]
        status["series_ready"] = status["user_products"] >= status["user_products_needed"]
        status["hybrid_ready"] = status["total_products"] >= status["total_products_needed"]
        
        return status

    # ==================== 目标1: 动漫渊源推荐 ====================

    def recommend_by_tags(self, user_id, top_n=10):
        """基于标签的推荐：分析用户历史商品的动漫渊源，推荐同系列"""
        # 获取用户推荐过的商品
        user_products = self.storage.get_user_recommended_products(user_id)
        if not user_products:
            return []

        # 统计用户偏好标签的频率
        series_freq = defaultdict(int)
        model_freq = defaultdict(int)
        type_freq = defaultdict(int)

        for p in user_products:
            if p.tags_series:
                series_freq[p.tags_series] += 1
            if p.tags_model:
                model_freq[p.tags_model] += 1
            if p.tags_type:
                type_freq[p.tags_type] += 1

        # 获取所有商品
        all_products = self.storage.get_all_products()
        user_product_ids = {p.product_id for p in user_products}

        # 对候选商品打分
        candidates = []
        for product in all_products:
            if product.product_id in user_product_ids:
                continue

            score = 0.0
            explanation_parts = []

            # 系列匹配（权重最高）
            if product.tags_series and product.tags_series in series_freq:
                series_score = series_freq[product.tags_series] / max(sum(series_freq.values()), 1)
                score += series_score * 0.4
                explanation_parts.append(f"同作品[{product.tags_series}]")

            # 机体名称匹配
            if product.tags_model and product.tags_model in model_freq:
                model_score = model_freq[product.tags_model] / max(sum(model_freq.values()), 1)
                score += model_score * 0.4
                explanation_parts.append(f"同机体[{product.tags_model}]")

            # 类型匹配
            if product.tags_type and product.tags_type in type_freq:
                type_score = type_freq[product.tags_type] / max(sum(type_freq.values()), 1)
                score += type_score * 0.2
                explanation_parts.append(f"同类型[{product.tags_type}]")

            if score > 0:
                candidates.append(RecommendationResult(
                    product=product,
                    score=score,
                    strategy="tags",
                    explanation="、".join(explanation_parts),
                ))

        candidates.sort(key=lambda x: x.score, reverse=True)
        return candidates[:top_n]

    # ==================== 目标2: 搜索关联推荐 ====================

    def recommend_by_search_history(self, user_id, top_n=10):
        """基于搜索关联：搜了A的人也搜了B（拼音模糊匹配）"""
        # 获取当前用户的搜索关键词
        user_kw_list = self.storage.get_user_search_keywords(user_id)
        if not user_kw_list:
            return []

        # 构建当前用户关键词的拼音键映射
        user_pinyin = build_pinyin_groups(user_kw_list)
        user_pinyin_set = set(user_pinyin.keys())

        # 获取所有搜索记录，按用户分组
        all_records = self.storage.get_all_search_records()
        user_keyword_map = defaultdict(set)  # user_id -> {keyword1, keyword2, ...}
        for record in all_records:
            user_keyword_map[record.user_id].add(record.keyword)

        # 收集所有唯一关键词，建立全局拼音键→原始词映射（用于后续查商品）
        all_unique_keywords = set()
        for keywords in user_keyword_map.values():
            all_unique_keywords.update(keywords)
        all_kw_pinyin = build_pinyin_groups(all_unique_keywords)

        # 计算关键词共现（基于拼音键）
        co_occurrence = defaultdict(int)
        pinyin_key_count = defaultdict(int)

        for uid, keywords in user_keyword_map.items():
            other_pinyin = build_pinyin_groups(keywords)
            other_pinyin_set = set(other_pinyin.keys())

            for pk in other_pinyin_set:
                pinyin_key_count[pk] += 1

            # 用拼音键做交集，检查是否与当前用户有共同关键词
            common_pinyin = user_pinyin_set & other_pinyin_set
            if common_pinyin and uid != user_id:
                # 该用户搜索了但当前用户没搜的关键词（拼音键差集）
                new_pinyin = other_pinyin_set - user_pinyin_set
                for new_pk in new_pinyin:
                    co_occurrence[new_pk] += len(common_pinyin)

        if not co_occurrence:
            return []

        # 按共现度排序
        related_pinyin_keys = sorted(co_occurrence.items(), key=lambda x: x[1], reverse=True)

        # 通过拼音键找到数据库原始关键词，查找推荐商品
        user_product_ids = {p.product_id for p in self.storage.get_user_recommended_products(user_id)}
        candidates = []
        seen_product_ids = set()

        for pinyin_key, co_count in related_pinyin_keys[:10]:
            # 找到该拼音键对应的所有数据库原始关键词
            db_keywords = all_kw_pinyin.get(pinyin_key, [])
            # 取第一个原始关键词作为显示用
            display_keyword = db_keywords[0] if db_keywords else pinyin_key

            # 方式1: 通过 search_tasks → recommendations 关系查找商品
            for db_kw in db_keywords:
                keyword_products = self.storage.get_products_by_search_keyword(db_kw)
                for product in keyword_products:
                    if product.product_id in user_product_ids:
                        continue
                    if product.product_id in seen_product_ids:
                        continue
                    total_pk_count = max(pinyin_key_count.get(pinyin_key, 1), 1)
                    score = co_count / total_pk_count
                    candidates.append(RecommendationResult(
                        product=product,
                        score=score,
                        strategy="search",
                        explanation=f"搜索'{display_keyword}'的用户也搜索了此商品",
                    ))
                    seen_product_ids.add(product.product_id)

            # 方式2: 标题/标签模糊匹配作为补充
            all_products = self.storage.get_all_products()
            for product in all_products:
                if product.product_id in user_product_ids:
                    continue
                if product.product_id in seen_product_ids:
                    continue
                matched = False
                for db_kw in db_keywords:
                    if db_kw in (product.title or "") or db_kw in (product.tags_model or ""):
                        matched = True
                        break
                if matched:
                    total_pk_count = max(pinyin_key_count.get(pinyin_key, 1), 1)
                    score = co_count / total_pk_count
                    candidates.append(RecommendationResult(
                        product=product,
                        score=score,
                        strategy="search",
                        explanation=f"搜索'{display_keyword}'的用户也搜索了此商品",
                    ))
                    seen_product_ids.add(product.product_id)

        candidates.sort(key=lambda x: x.score, reverse=True)
        return candidates[:top_n]

    # ==================== 目标3: 系列过滤推荐 ====================

    def recommend_by_series(self, user_id, top_n=10):
        """系列过滤：搜索了MG，推荐同机体的HG/RG/PG等（拼音模糊匹配机体名）"""
        user_products = self.storage.get_user_recommended_products(user_id)
        if not user_products:
            return []

        user_product_ids = {p.product_id for p in user_products}

        # 按拼音键分组收集用户已拥有的 grade
        model_pinyin = {}  # pinyin_key -> set of original model names
        model_grades_by_pinyin = {}  # pinyin_key -> set of grades

        for p in user_products:
            if p.tags_model:
                pk = keyword_to_pinyin_key(p.tags_model)
                model_pinyin.setdefault(pk, set()).add(p.tags_model)
                model_grades_by_pinyin.setdefault(pk, set())
                if p.tags_grade:
                    model_grades_by_pinyin[pk].add(p.tags_grade)

        if not model_grades_by_pinyin:
            return []

        # 获取所有商品，按拼音键匹配 model
        all_products = self.storage.get_all_products()
        candidates = []

        for product in all_products:
            if not product.tags_model or not product.tags_grade:
                continue
            if product.product_id in user_product_ids:
                continue

            prod_model_pk = keyword_to_pinyin_key(product.tags_model)
            if prod_model_pk not in model_grades_by_pinyin:
                continue

            owned_grades = model_grades_by_pinyin[prod_model_pk]
            if product.tags_grade in owned_grades:
                continue

            # 候选推荐
            grade_priority = self._get_grade_priority(product.tags_grade)
            score = grade_priority / 10.0

            # 用用户的原始model名做说明
            orig_models = model_pinyin.get(prod_model_pk, {product.tags_model})
            display_model = next(iter(orig_models))

            candidates.append(RecommendationResult(
                product=product,
                score=score,
                strategy="series",
                explanation=f"{display_model}的{product.tags_grade}版本",
            ))

        candidates.sort(key=lambda x: x.score, reverse=True)
        return candidates[:top_n]

    @staticmethod
    def _get_grade_priority(grade):
        """系列等级优先级（越高越好）"""
        priority_map = {
            "HG": 1, "RG": 3, "MG": 5, "MGEX": 6,
            "PG": 8, "MEGA": 7, "MB": 9, "MR魂": 8, "R魂": 7,
        }
        return priority_map.get(grade, 2)

    # ==================== 目标4: 混合推荐（融合颜值评分） ====================

    def recommend_hybrid(self, user_id, top_n=20):
        """混合推荐：综合标签+搜索+系列+颜值评分"""
        # 获取各策略的推荐结果
        tags_results = self.recommend_by_tags(user_id, 50)
        search_results = self.recommend_by_search_history(user_id, 50)
        series_results = self.recommend_by_series(user_id, 20)

        # 合并去重
        product_scores = {}  # product_id -> {tag_score, search_score, series_score, product}

        for result in tags_results:
            pid = result.product.product_id
            if pid not in product_scores:
                product_scores[pid] = {
                    "product": result.product,
                    "tag_score": 0, "search_score": 0, "series_score": 0,
                    "explanations": [],
                }
            product_scores[pid]["tag_score"] = result.score
            product_scores[pid]["explanations"].append(result.explanation)

        for result in search_results:
            pid = result.product.product_id
            if pid not in product_scores:
                product_scores[pid] = {
                    "product": result.product,
                    "tag_score": 0, "search_score": 0, "series_score": 0,
                    "explanations": [],
                }
            product_scores[pid]["search_score"] = result.score
            product_scores[pid]["explanations"].append(result.explanation)

        for result in series_results:
            pid = result.product.product_id
            if pid not in product_scores:
                product_scores[pid] = {
                    "product": result.product,
                    "tag_score": 0, "search_score": 0, "series_score": 0,
                    "explanations": [],
                }
            product_scores[pid]["series_score"] = result.score
            product_scores[pid]["explanations"].append(result.explanation)

        # 计算综合得分
        candidates = []
        for pid, data in product_scores.items():
            product = data["product"]
            appearance_norm = product.appearance_score / 5.0 if product.appearance_score else 0
            quality_norm = product.quality_score / 5.0 if product.quality_score else 0

            final_score = (
                data["tag_score"] * 0.30
                + data["search_score"] * 0.25
                + data["series_score"] * 0.15
                + appearance_norm * 0.15
                + quality_norm * 0.15
            )

            candidates.append(RecommendationResult(
                product=product,
                score=final_score,
                strategy="hybrid",
                explanation="；".join(filter(None, data["explanations"])),
            ))

        candidates.sort(key=lambda x: x.score, reverse=True)
        return candidates[:top_n]
