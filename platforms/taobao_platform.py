"""
淘宝平台实现
"""
import random
import time

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from config import TAOBAO_SEARCH_URL, PROMPT_TAOBAO
from platforms.base_platform import BasePlatform
from core.human_behavior import (
    human_delay, human_type, human_scroll, random_mouse_move,
)


class TaobaoPlatform(BasePlatform):

    def get_platform_name(self):
        return "taobao"

    def get_platform_label(self):
        return "淘宝"

    def get_home_url(self):
        return TAOBAO_SEARCH_URL

    def get_analysis_prompt(self):
        return PROMPT_TAOBAO

    def check_login_status(self, page):
        try:
            page.wait_for_load_state("domcontentloaded", timeout=15000)
            human_delay("page_load")

            # 检查是否被重定向到登录页
            current_url = page.url
            if "login" in current_url.lower():
                return False

            # 检查是否有登录弹窗
            login_modal_selectors = [
                'text=手机扫码',
                'text=扫码登录',
                'text=密码登录',
                'text=安全登录',
            ]
            for selector in login_modal_selectors:
                try:
                    el = page.locator(selector).first
                    if el.is_visible(timeout=2000):
                        return False
                except Exception:
                    continue

            # 淘宝常见的未登录标识
            for selector in ['text=请登录', 'text=亲，请登录']:
                try:
                    el = page.locator(selector).first
                    if el.is_visible(timeout=2000):
                        return False
                except Exception:
                    continue

            return True
        except PlaywrightTimeoutError:
            return True
        except Exception:
            return False

    def search_keyword(self, page, keyword):
        print(f"\n正在搜索: {keyword}")

        for _ in range(random.randint(1, 3)):
            random_mouse_move(page)
        human_delay("before_search")

        # 淘宝搜索框选择器
        search_input = None
        for selector in [
            'input[name="q"]',
            'input[id="q"]',
            'input[type="search"]',
            'input[placeholder*="搜索"]',
        ]:
            try:
                el = page.locator(selector).first
                if el.is_visible(timeout=3000):
                    search_input = el
                    break
            except Exception:
                continue

        if not search_input:
            print("未找到搜索框，尝试使用通用选择器...")
            search_input = page.locator("input").first

        human_delay("before_click")

        # 清空搜索框再输入
        search_input.click()
        human_delay("after_click")
        search_input.press("Control+a")
        time.sleep(0.2)

        human_type(page, search_input, keyword)
        human_delay("before_search")
        random_mouse_move(page)

        # 提交搜索
        human_delay("before_click")
        search_input.press("Enter")
        print("已提交搜索，等待结果加载...")

        try:
            page.wait_for_load_state("load", timeout=30000)
        except PlaywrightTimeoutError:
            pass  # 超时不崩溃，继续尝试
        human_delay("after_search")

    def collect_product_urls(self, page, max_count=10):
        print(f"\n正在收集商品链接（最多{max_count}个）...")

        # 滚动加载更多商品
        human_scroll(page, "down", times=3)
        page.evaluate("window.scrollTo(0, 0)")
        human_delay("page_load")

        product_urls = []

        # 淘宝商品链接选择器
        link_selectors = [
            'a[href*="item.taobao.com"]',
            'a[href*="detail.tmall.com"]',
            'a[href*="item.htm"]',
            '[class*="item"] a[href*="taobao"]',
            '[class*="Card"] a',
        ]

        for selector in link_selectors:
            if len(product_urls) >= max_count:
                break
            try:
                links = page.locator(selector).all()
                for link in links:
                    if len(product_urls) >= max_count:
                        break
                    href = link.get_attribute("href")
                    if not href:
                        continue
                    # 过滤非商品链接
                    if "item" not in href and "detail" not in href:
                        continue
                    # 补全URL
                    if href.startswith("//"):
                        href = "https:" + href
                    elif not href.startswith("http"):
                        href = "https:" + href
                    if href not in product_urls:
                        product_urls.append(href)
            except Exception:
                continue

        # 备用：通过图片父元素获取
        if not product_urls:
            try:
                images = page.locator('img[class*="pic"], img[class*="img"]').all()
                for img in images:
                    if len(product_urls) >= max_count:
                        break
                    try:
                        box = img.bounding_box()
                        if not box or box["width"] < 80 or box["height"] < 80:
                            continue
                        parent = img.locator("xpath=ancestor::a[1]")
                        if parent.count() > 0:
                            href = parent.first.get_attribute("href")
                            if href and ("item" in href or "detail" in href):
                                if href.startswith("//"):
                                    href = "https:" + href
                                if href not in product_urls:
                                    product_urls.append(href)
                    except Exception:
                        continue
            except Exception:
                pass

        print(f"收集到 {len(product_urls)} 个商品链接")
        return [{"url": u, "price": 0.0} for u in product_urls[:max_count]]

    def _extract_title(self, page):
        """从淘宝商品页提取标题"""
        try:
            for selector in [
                '[class*="mainTitle"]',
                '[class*="title"]',
                'h1',
                '#J_Title .tb-main-title',
            ]:
                el = page.locator(selector).first
                if el.is_visible(timeout=2000):
                    text = el.inner_text()
                    if text and len(text) > 2:
                        return text.strip()[:100]
        except Exception:
            pass
        return page.title() or ""
