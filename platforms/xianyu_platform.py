"""
闲鱼平台实现
"""
import random
import time

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

from config import XIANYU_URL, PROMPT_XIANYU
from platforms.base_platform import BasePlatform
from core.human_behavior import (
    human_delay, human_type, human_scroll, random_mouse_move,
)


class XianyuPlatform(BasePlatform):

    def get_platform_name(self):
        return "xianyu"

    def get_platform_label(self):
        return "闲鱼"

    def get_home_url(self):
        return XIANYU_URL

    def get_analysis_prompt(self):
        return PROMPT_XIANYU

    def check_login_status(self, page):
        try:
            page.wait_for_load_state("domcontentloaded", timeout=10000)
            human_delay("page_load")
            login_button = page.locator("text=登录").first
            if login_button.is_visible(timeout=3000):
                return False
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

        search_input = page.locator(
            'input[type="search"], input[placeholder*="搜索"], '
            'input.search-input, #searchInput'
        ).first

        if not search_input.is_visible(timeout=5000):
            search_input = page.locator("input").filter(has_text="").first

        human_delay("before_click")
        human_type(page, search_input, keyword)
        human_delay("before_search")
        random_mouse_move(page)

        human_delay("before_click")
        search_input.press("Enter")
        print("已提交搜索，等待结果加载...")

        try:
            page.wait_for_load_state("load", timeout=30000)
        except PlaywrightTimeoutError:
            pass
        human_delay("after_search")

    def collect_product_urls(self, page, max_count=10):
        print(f"\n正在收集商品链接和价格（最多{max_count}个）...")

        human_scroll(page, "down", times=3)
        page.evaluate("window.scrollTo(0, 0)")
        human_delay("page_load")

        # 用 JavaScript 一次性从搜索卡片中提取 URL 和价格
        items = page.evaluate("""(maxCount) => {
            const results = [];
            const seen = new Set();

            // 找所有指向商品详情的 <a> 标签
            const links = document.querySelectorAll('a[href*="/item/"], a[href*="item.goofish"]');
            for (const a of links) {
                if (results.length >= maxCount) break;

                let href = a.getAttribute('href');
                if (!href) continue;
                if (!href.startsWith('http')) href = 'https://www.goofish.com' + href;
                if (seen.has(href)) continue;
                seen.add(href);

                // 在卡片文本中查找价格：找 ¥ 后面的数字
                const text = a.innerText || '';
                let price = 0;
                const m = text.match(/[¥￥]\\s*(\\d+\\.?\\d*)/);
                if (m) price = parseFloat(m[1]);

                results.push({ url: href, price: price });
            }
            return results;
        }""", max_count)

        if not items:
            # 备用方案：通过图片父级 a 标签获取（无价格）
            images = self._get_product_images(page)
            for img in images:
                if len(items) >= max_count:
                    break
                try:
                    parent = img.locator("xpath=ancestor::a[1]")
                    if parent.count() > 0:
                        href = parent.first.get_attribute("href")
                        if href:
                            if not href.startswith("http"):
                                href = "https://www.goofish.com" + href
                            if not any(it["url"] == href for it in items):
                                # 尝试从卡片文本提取价格
                                price = 0.0
                                try:
                                    card_text = parent.first.inner_text()
                                    import re
                                    m = re.search(r'[¥￥]\s*(\d+\.?\d*)', card_text)
                                    if m:
                                        price = float(m.group(1))
                                except Exception:
                                    pass
                                items.append({"url": href, "price": price})
                except Exception:
                    continue

        print(f"收集到 {len(items)} 个商品")
        for it in items:
            if it["price"] > 0:
                print(f"  {it['url'][-20:]} -> ¥{it['price']}")
        return items[:max_count]

    def _get_product_images(self, page):
        """获取搜索结果中的商品图片元素"""
        selectors = [
            'img[class*="image"]',
            'img[class*="img"]',
            '[class*="feeds"] img',
            '[class*="item"] img',
            '[class*="card"] img',
            '[class*="product"] img',
            '[class*="goods"] img',
        ]

        for selector in selectors:
            try:
                images = page.locator(selector).all()
                valid_images = []
                for img in images:
                    try:
                        box = img.bounding_box()
                        if box and box["width"] > 100 and box["height"] > 100:
                            valid_images.append(img)
                    except Exception:
                        continue

                if valid_images:
                    print(f"使用选择器 '{selector}' 找到 {len(valid_images)} 个商品图片")
                    return valid_images
            except Exception:
                continue

        return []

    def _extract_title(self, page):
        """从闲鱼商品页提取标题"""
        # 无意义的页面通用标题，需要过滤
        invalid_titles = {"为你推荐", "闲鱼", "闲鱼-", "咸鱼", "转转", ""}

        try:
            # 闲鱼商品页标题选择器（优先级从高到低）
            for selector in [
                '[class*="title-text"]',
                '[class*="detail"] [class*="title"]',
                '[class*="item-title"]',
                '[class*="product-title"]',
                '[class*="goods-title"]',
                '[class*="title"]',
                'h1',
                '[class*="name"]',
            ]:
                el = page.locator(selector).first
                if el.is_visible(timeout=2000):
                    text = el.inner_text()
                    if text and len(text) > 2 and text.strip() not in invalid_titles:
                        return text.strip()[:100]
        except Exception:
            pass

        # 回退到 page.title()，但也过滤无意义标题
        title = page.title() or ""
        if title.strip() in invalid_titles:
            return ""
        return title
