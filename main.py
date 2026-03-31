"""
高达模型搜索推荐系统 - 主入口
支持闲鱼/淘宝搜索分析 + 协同过滤推荐
"""
import os
import sys

from playwright.sync_api import sync_playwright

from config import DATA_DIR, SCREENSHOTS_DIR, MAX_PRODUCTS
from core.browser_service import BrowserService
from core.ai_service import AIService
from core.storage_service import StorageService
from core.human_behavior import human_delay, random_mouse_move
from platforms.xianyu_platform import XianyuPlatform
from platforms.taobao_platform import TaobaoPlatform
from recommendation.recommendation_service import RecommendationService
from models.data_models import Product

import random
import time


def ensure_dirs():
    """确保必要目录存在"""
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(SCREENSHOTS_DIR, exist_ok=True)


def show_main_menu(username):
    """显示主菜单"""
    print(f"\n{'='*50}")
    print(f"     高达模型搜索推荐系统")
    print(f"{'='*50}")
    print(f"  当前用户: {username}")
    print(f"{'─'*50}")
    print(f"  1. 搜索闲鱼")
    print(f"  2. 搜索淘宝")
    print(f"  3. 查看推荐")
    print(f"  4. 查看搜索历史")
    print(f"  5. 切换用户")
    print(f"  0. 退出")
    print(f"{'='*50}")
    return input("请选择操作: ").strip()


def show_recommendation_menu():
    """显示推荐子菜单"""
    print(f"\n{'─'*40}")
    print(f"  推荐策略选择")
    print(f"{'─'*40}")
    print(f"  1. 动漫渊源推荐（同系列/同作品模型）")
    print(f"  2. 搜索关联推荐（别人也搜了）")
    print(f"  3. 系列推荐（同机体其他系列版本）")
    print(f"  4. 综合推荐（混合算法）")
    print(f"  0. 返回上级")
    print(f"{'─'*40}")
    return input("请选择: ").strip()


def handle_search(platform, user_id, ai_service, storage, rec_service):
    """处理搜索流程"""
    keyword = input("\n请输入搜索关键词: ").strip()
    if not keyword:
        print("关键词不能为空！")
        return

    # 记录搜索历史
    storage.save_search_record(user_id, keyword, platform.get_platform_name())

    label = platform.get_platform_label()
    print(f"\n启动浏览器搜索{label}...")
    print("（已启用人类行为模拟，操作会有随机延迟）\n")

    stats = {"total": 0, "recommended": 0, "not_recommended": 0, "failed": 0}

    with sync_playwright() as p:
        browser_service = BrowserService()
        page = browser_service.initialize(p, platform.get_platform_name())

        # 访问平台
        url = platform.get_home_url()
        print(f"正在访问{label}: {url}")
        page.goto(url)
        page.wait_for_load_state("networkidle", timeout=30000)
        human_delay("page_load")

        # 模拟人类浏览
        for _ in range(random.randint(2, 4)):
            random_mouse_move(page)
            time.sleep(random.uniform(0.3, 0.7))

        # 检查登录
        if not platform.check_login_status(page):
            platform.wait_for_manual_login(page, browser_service)
        else:
            print("已检测到登录状态")

        # 搜索
        platform.search_keyword(page, keyword)

        # 收集商品链接
        product_items = platform.collect_product_urls(page, MAX_PRODUCTS)

        if not product_items:
            print(f"\n未找到任何商品，请检查搜索关键词或页面结构")
            input("\n按回车键关闭浏览器...")
            browser_service.close()
            return

        # 逐个分析商品
        print(f"\n{'='*50}")
        print(f"开始分析 {len(product_items)} 个商品")
        print(f"{'='*50}")

        prompt = platform.get_analysis_prompt()
        tag_confirmed = False  # 标签是否已确认（相同结果出现2次即确认）
        tag_cache = {}         # 缓存已确认的标签
        tag_attempts = []      # 记录每次标签结果

        for i, item in enumerate(product_items):
            product_url = item["url"]
            search_price = item.get("price", 0.0)
            stats["total"] += 1

            # 访问并截图
            screenshot_path, title, detail_price = platform.visit_and_screenshot(page, product_url, i + 1)

            # 优先使用搜索页价格，详情页价格作为备用
            price = search_price if search_price > 0 else detail_price

            if not screenshot_path:
                stats["failed"] += 1
                continue

            # AI分析
            print(f"  正在AI分析...")
            result = ai_service.analyze_product(screenshot_path, prompt)
            is_recommended, reason = ai_service.parse_analysis_result(result)

            # 保存商品到数据库
            product = Product(
                url=product_url,
                platform=platform.get_platform_name(),
                title=title,
                price=price,
            )
            product_id = storage.save_product(product)

            # 保存推荐记录
            storage.save_recommendation(user_id, product_id, is_recommended, reason)

            if is_recommended:
                stats["recommended"] += 1
                print(f"  --> 推荐 - {reason}")

                if tag_confirmed:
                    # 标签已确认，直接复用缓存
                    print(f"  标签(复用): {tag_cache.get('series','?')} / {tag_cache.get('model','?')} / {tag_cache.get('grade','?')}")
                    storage.update_product_tags(product_id, tag_cache)
                    # 仍然需要评分（每个商品评分不同）
                    rec_service.scoring_engine.score_and_save(product_id, screenshot_path)
                else:
                    # 标签未确认，调用AI分析
                    tags, scores = rec_service.process_new_product(product_id, title, screenshot_path, keyword)
                    if tags and any(tags.values()):
                        tag_attempts.append(tags)
                        # 检查是否有2次相同结果
                        if len(tag_attempts) >= 2:
                            last = tag_attempts[-1]
                            for prev in tag_attempts[:-1]:
                                if (prev.get("series") == last.get("series")
                                        and prev.get("model") == last.get("model")
                                        and prev.get("grade") == last.get("grade")):
                                    tag_confirmed = True
                                    tag_cache = last
                                    print(f"  标签已确认，后续商品将复用此标签")
                                    break
            else:
                stats["not_recommended"] += 1
                print(f"  --> 不推荐 - {reason}")
                # 不推荐的商品也打标签（推荐算法需要），但跳过评分
                rec_service.tagging_engine.generate_and_save_tags(product_id, title, keyword)

            # 删除截图
            try:
                os.remove(screenshot_path)
            except Exception:
                pass

        # 打印统计
        print(f"\n{'='*50}")
        print(f"分析完成！统计结果：")
        print(f"  总计分析: {stats['total']} 个")
        print(f"  推荐: {stats['recommended']} 个")
        print(f"  不推荐: {stats['not_recommended']} 个")
        print(f"  失败: {stats['failed']} 个")
        print(f"{'='*50}")

        input("\n按回车键关闭浏览器...")
        browser_service.close()


def handle_recommendation(user_id, rec_service):
    """处理推荐查看"""
    # 先显示数据积累状态
    status = rec_service.display_data_status(user_id)
    
    while True:
        choice = show_recommendation_menu()

        if choice == "1":
            if not status["tags_ready"]:
                print("\n数据不足，该策略暂不可用（请先多搜索几次）")
            else:
                results = rec_service.get_recommendations(user_id, "tags")
                rec_service.display_recommendations(results, "动漫渊源")
        elif choice == "2":
            if not status["search_ready"]:
                print("\n数据不足，该策略暂不可用（需要更多用户数据）")
            else:
                results = rec_service.get_recommendations(user_id, "search")
                rec_service.display_recommendations(results, "搜索关联")
        elif choice == "3":
            if not status["series_ready"]:
                print("\n数据不足，该策略暂不可用（请先多搜索几次）")
            else:
                results = rec_service.get_recommendations(user_id, "series")
                rec_service.display_recommendations(results, "系列")
        elif choice == "4":
            if not status["hybrid_ready"]:
                print("\n数据不足，该策略暂不可用（请先积累更多商品数据）")
            else:
                results = rec_service.get_recommendations(user_id, "hybrid")
                rec_service.display_recommendations(results, "综合")
        elif choice == "0":
            break
        else:
            print("无效选项")


def handle_search_history(user_id, storage):
    """查看搜索历史"""
    history = storage.get_user_search_history(user_id, limit=20)
    if not history:
        print("\n暂无搜索记录")
        return

    print(f"\n{'='*50}")
    print(f"  搜索历史（最近20条）")
    print(f"{'='*50}")
    for i, record in enumerate(history, 1):
        platform_label = "闲鱼" if record.platform == "xianyu" else "淘宝"
        print(f"  {i}. [{platform_label}] {record.keyword} ({record.searched_at})")
    print(f"{'='*50}")


def main():
    ensure_dirs()

    # 初始化AI服务
    print("初始化AI分析模块...")
    try:
        ai_service = AIService()
    except ValueError as e:
        print(f"错误: {e}")
        return
    print("AI模块初始化成功")

    # 初始化存储
    storage = StorageService()

    # 初始化推荐服务
    rec_service = RecommendationService(ai_service, storage)

    # 平台实例
    xianyu = XianyuPlatform()
    taobao = TaobaoPlatform()

    # 用户登录
    print(f"\n{'='*50}")
    print(f"  欢迎使用高达模型搜索推荐系统")
    print(f"{'='*50}")
    username = input("请输入用户名（新用户自动创建）: ").strip()
    if not username:
        username = "default"

    user_id = storage.get_or_create_user(username)
    history_count = len(storage.get_user_search_history(user_id))
    print(f"欢迎, {username}！（已有 {history_count} 条搜索记录）")

    # 主循环
    try:
        while True:
            choice = show_main_menu(username)

            if choice == "1":
                handle_search(xianyu, user_id, ai_service, storage, rec_service)
            elif choice == "2":
                handle_search(taobao, user_id, ai_service, storage, rec_service)
            elif choice == "3":
                handle_recommendation(user_id, rec_service)
            elif choice == "4":
                handle_search_history(user_id, storage)
            elif choice == "5":
                username = input("请输入新用户名: ").strip()
                if username:
                    user_id = storage.get_or_create_user(username)
                    history_count = len(storage.get_user_search_history(user_id))
                    print(f"已切换到用户: {username}（{history_count} 条搜索记录）")
                else:
                    print("用户名不能为空")
            elif choice == "0":
                print("\n再见！")
                break
            else:
                print("无效选项，请重新选择")
    finally:
        storage.close()


if __name__ == "__main__":
    main()
