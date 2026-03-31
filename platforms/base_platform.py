"""
平台抽象基类
定义所有电商平台的统一操作接口
"""
import os
import random
import time
from abc import ABC, abstractmethod

from config import SCREENSHOTS_DIR, MAX_PRODUCTS
from core.human_behavior import human_delay, human_type, human_scroll, random_mouse_move


class BasePlatform(ABC):

    @abstractmethod
    def get_platform_name(self):
        """返回平台名称标识，如 'xianyu' / 'taobao'"""
        pass

    @abstractmethod
    def get_platform_label(self):
        """返回平台中文名，如 '闲鱼' / '淘宝'"""
        pass

    @abstractmethod
    def get_home_url(self):
        """返回平台首页/搜索页URL"""
        pass

    @abstractmethod
    def get_analysis_prompt(self):
        """返回AI分析的提示词"""
        pass

    @abstractmethod
    def check_login_status(self, page):
        """检查是否已登录，返回bool"""
        pass

    @abstractmethod
    def search_keyword(self, page, keyword):
        """在搜索框输入关键词并提交搜索"""
        pass

    @abstractmethod
    def collect_product_urls(self, page, max_count=MAX_PRODUCTS):
        """收集搜索结果中的商品URL列表"""
        pass

    def wait_for_manual_login(self, page, browser_service):
        """等待用户手动登录"""
        label = self.get_platform_label()
        print(f"\n{'='*50}")
        print(f"检测到{label}未登录状态，请在浏览器中手动登录")
        print(f"登录完成后，请按回车键继续...")
        print(f"{'='*50}\n")

        input()
        page.wait_for_load_state("networkidle", timeout=60000)
        human_delay("page_load")
        browser_service.save_auth_state(self.get_platform_name())
        print("登录完成！")

    def visit_and_screenshot(self, page, product_url, index):
        """访问商品详情页并截图，带重试"""
        os.makedirs(SCREENSHOTS_DIR, exist_ok=True)

        print(f"\n[{index}/{MAX_PRODUCTS}] 正在访问商品...")
        human_delay("between_products")

        for attempt in range(2):  # 最多重试1次
            try:
                page.goto(product_url, timeout=45000)
                page.wait_for_load_state("networkidle", timeout=30000)
                human_delay("page_load")

                # 模拟人类浏览行为
                for _ in range(random.randint(1, 2)):
                    random_mouse_move(page)

                human_scroll(page, "down", times=1)
                page.evaluate("window.scrollTo(0, 0)")
                human_delay("before_screenshot")

                # 截图前：将鼠标移到安全位置，避免悬停触发图片放大浮层遮挡价格
                page.mouse.move(10, 10)
                time.sleep(0.3)

                # 关闭可能的弹窗/浮层/遮罩
                page.evaluate("""() => {
                    // 移除常见的图片预览浮层、遮罩
                    const selectors = [
                        '[class*="preview"]', '[class*="viewer"]',
                        '[class*="lightbox"]', '[class*="overlay"]',
                        '[class*="modal"]', '[class*="mask"]',
                        '[class*="zoom"]', '[class*="magnify"]',
                        '[class*="image-view"]', '[class*="gallery"]'
                    ];
                    for (const sel of selectors) {
                        document.querySelectorAll(sel).forEach(el => {
                            const style = window.getComputedStyle(el);
                            // 只移除浮动/固定定位的遮挡层
                            if (style.position === 'fixed' || style.position === 'absolute') {
                                if (parseInt(style.zIndex) > 10 || style.zIndex === 'auto') {
                                    el.style.display = 'none';
                                }
                            }
                        });
                    }
                }""")
                time.sleep(0.2)

                # 截图
                screenshot_path = os.path.join(
                    SCREENSHOTS_DIR,
                    f"product_{self.get_platform_name()}_{index}_{int(time.time())}.png"
                )
                page.screenshot(path=screenshot_path, full_page=False)
                print(f"  截图已保存")

                # 尝试从页面提取标题
                title = self._extract_title(page)

                # 提取价格
                price = self._extract_price(page)
                if price > 0:
                    print(f"  提取到价格: ¥{price}")

                return screenshot_path, title, price
            except Exception as e:
                if attempt == 0:
                    print(f"  访问失败，正在重试... ({e})")
                    time.sleep(3)
                    continue
                else:
                    print(f"  访问商品页面失败: {e}")
                    return None, "", 0.0

        return None, "", 0.0

    def _extract_title(self, page):
        """尝试从页面提取商品标题"""
        invalid_titles = {"为你推荐", "闲鱼", "闲鱼-", "咸鱼", ""}
        try:
            title = page.title() or ""
            if title.strip() in invalid_titles:
                return ""
            return title
        except Exception:
            return ""

    def _extract_price(self, page):
        """从商品详情页提取价格，返回浮点数，失败返回0.0"""
        try:
            price = page.evaluate("""() => {
                // 方法1: 直接找包含价格的元素（闲鱼/淘宝通用选择器）
                const priceSelectors = [
                    '[class*="price"] [class*="int"]',
                    '[class*="price"] [class*="number"]',
                    '[class*="Price"] [class*="int"]',
                    '[class*="price-text"]',
                    '[class*="priceText"]',
                    '[class*="price"] span',
                    '[class*="price"]',
                ];
                
                for (const sel of priceSelectors) {
                    const els = document.querySelectorAll(sel);
                    for (const el of els) {
                        const text = el.innerText || el.textContent || '';
                        // 匹配纯数字或带小数点的价格
                        const match = text.replace(/[¥￥,\\s]/g, '').match(/^(\\d+\\.?\\d*)$/);
                        if (match) {
                            const val = parseFloat(match[1]);
                            if (val > 0 && val < 1000000) return val;
                        }
                    }
                }
                
                // 方法2: 全页面文本扫描，找 ¥ 后面的数字
                const body = document.body.innerText || '';
                const priceMatch = body.match(/[¥￥]\\s*(\\d+\\.?\\d*)/);
                if (priceMatch) {
                    const val = parseFloat(priceMatch[1]);
                    if (val > 0 && val < 1000000) return val;
                }
                
                return 0;
            }""")
            return float(price) if price else 0.0
        except Exception:
            return 0.0
