"""
闲鱼自动化搜索分析工具
功能：
1. 打开闲鱼网站并登录
2. 搜索关键词
3. 点击商品图片进入详情页截图
4. 调用GPT-4o分析商品（高达模型：配件齐全、氧化发黄、商家信用）
5. 保存推荐商品的URL

特性：模拟人类操作行为，添加随机延迟防止被检测
"""

import os
import json
import random
import time
import base64
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from openai import OpenAI

# ==================== 配置区域 ====================
# 阿里云百炼 API配置
OPENAI_API_KEY = "sk-32378c3576e74b67aa3ec902d0e7c229"
OPENAI_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
# 使用通义千问视觉模型
AI_MODEL = "qwen-vl-max"  # 或 qwen-vl-plus

# 搜索配置
MAX_PRODUCTS = 3  # 最多分析的商品数量

# 文件路径配置
STORAGE_FILE = "auth_state.json"      # 登录状态保存文件
SCREENSHOTS_DIR = "screenshots"        # 临时截图目录
RESULTS_FILE = "recommended_products.json"  # 推荐商品保存文件
XIANYU_URL = "https://www.goofish.com"  # 闲鱼网址

# 分析提示词（针对高达模型）
ANALYSIS_PROMPT = """你是一个二手高达模型鉴定专家。请分析这张闲鱼商品截图，判断是否值得购买。

请重点关注以下几点：
1. 配件是否齐全（说明书、贴纸、武器配件、支架等）
2. 是否有氧化发黄的迹象（白色/浅色部件变黄）
3. 商家的信用等级和评价
4. 价格是否合理
5. 商品描述是否详细真实

请只回复以下两种结果之一：
- 如果推荐购买，回复：推荐|原因简述（20字内）
- 如果不推荐，回复：不推荐|原因简述（20字内）

示例回复：
推荐|配件齐全无氧化价格合理
不推荐|明显发黄配件缺失"""

# 延迟配置（秒）
DELAY_CONFIG = {
    "page_load": (2.0, 4.0),
    "before_type": (0.5, 1.5),
    "typing_interval": (0.08, 0.25),
    "after_type": (0.8, 1.5),
    "before_click": (0.3, 0.8),
    "after_click": (0.5, 1.2),
    "before_search": (1.0, 2.0),
    "after_search": (3.0, 5.0),
    "scroll_pause": (0.5, 1.5),
    "before_screenshot": (2.0, 4.0),
    "between_products": (2.0, 4.0),
    "before_back": (1.5, 3.0),  # 返回前等待
}

# ==================== 工具函数 ====================

def human_delay(delay_type):
    """模拟人类操作延迟"""
    min_delay, max_delay = DELAY_CONFIG.get(delay_type, (0.5, 1.0))
    delay = random.uniform(min_delay, max_delay)
    time.sleep(delay)
    return delay


def human_type(page, element, text):
    """模拟人类打字"""
    human_delay("before_type")
    element.click()
    human_delay("after_click")
    
    for char in text:
        element.type(char, delay=0)
        min_interval, max_interval = DELAY_CONFIG["typing_interval"]
        time.sleep(random.uniform(min_interval, max_interval))
        if random.random() < 0.1:
            time.sleep(random.uniform(0.3, 0.6))
    
    human_delay("after_type")


def human_scroll(page, direction="down", times=None):
    """模拟人类滚动页面"""
    if times is None:
        times = random.randint(2, 4)
    
    for _ in range(times):
        scroll_amount = random.randint(200, 500)
        if direction == "up":
            scroll_amount = -scroll_amount
        page.mouse.wheel(0, scroll_amount)
        human_delay("scroll_pause")


def random_mouse_move(page):
    """随机移动鼠标"""
    viewport = page.viewport_size
    if viewport:
        x = random.randint(100, viewport["width"] - 100)
        y = random.randint(100, viewport["height"] - 100)
        page.mouse.move(x, y)
        time.sleep(random.uniform(0.1, 0.3))


def ensure_dir(path):
    """确保目录存在"""
    if not os.path.exists(path):
        os.makedirs(path)


def load_auth_state():
    """加载已保存的登录状态"""
    if os.path.exists(STORAGE_FILE):
        try:
            with open(STORAGE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            print("登录状态文件损坏，将重新登录")
            return None
    return None


def save_auth_state(context):
    """保存登录状态到文件"""
    storage = context.storage_state()
    with open(STORAGE_FILE, 'w', encoding='utf-8') as f:
        json.dump(storage, f, ensure_ascii=False, indent=2)
    print(f"登录状态已保存到 {STORAGE_FILE}")


def load_recommended_products():
    """加载已保存的推荐商品"""
    if os.path.exists(RESULTS_FILE):
        try:
            with open(RESULTS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def save_recommended_products(products):
    """保存推荐商品列表"""
    with open(RESULTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(products, f, ensure_ascii=False, indent=2)


# ==================== OpenAI 分析 ====================

def init_openai_client():
    """初始化OpenAI客户端"""
    api_key = OPENAI_API_KEY or os.environ.get("OPENAI_API_KEY")
    if not api_key:
        print("\n错误：未配置OpenAI API Key！")
        print("请在脚本中设置 OPENAI_API_KEY 或设置环境变量")
        return None
    
    kwargs = {"api_key": api_key}
    if OPENAI_BASE_URL:
        kwargs["base_url"] = OPENAI_BASE_URL
    
    return OpenAI(**kwargs)


def encode_image_to_base64(image_path):
    """将图片转换为base64"""
    with open(image_path, "rb") as f:
        return base64.b64encode(f.read()).decode('utf-8')


def analyze_product_with_gpt(client, screenshot_path):
    """使用AI分析商品截图"""
    try:
        base64_image = encode_image_to_base64(screenshot_path)
        
        response = client.chat.completions.create(
            model=AI_MODEL,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": ANALYSIS_PROMPT},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=100
        )
        
        result = response.choices[0].message.content.strip()
        return result
    except Exception as e:
        print(f"  GPT分析出错: {e}")
        return None


def parse_analysis_result(result):
    """解析GPT分析结果"""
    if not result:
        return False, "分析失败"
    
    result = result.strip()
    if result.startswith("推荐"):
        parts = result.split("|", 1)
        reason = parts[1] if len(parts) > 1 else ""
        return True, reason
    elif result.startswith("不推荐"):
        parts = result.split("|", 1)
        reason = parts[1] if len(parts) > 1 else ""
        return False, reason
    else:
        if "推荐" in result and "不推荐" not in result:
            return True, result[:30]
        return False, result[:30]


# ==================== 页面操作 ====================

def check_login_status(page):
    """检查是否已登录"""
    try:
        page.wait_for_load_state("networkidle", timeout=10000)
        human_delay("page_load")
        
        login_button = page.locator('text=登录').first
        if login_button.is_visible(timeout=3000):
            return False
        return True
    except PlaywrightTimeoutError:
        return True
    except Exception:
        return False


def wait_for_manual_login(page, context):
    """等待用户手动登录"""
    print("\n" + "="*50)
    print("检测到未登录状态，请在浏览器中手动登录")
    print("登录完成后，请按回车键继续...")
    print("="*50 + "\n")
    
    input()
    page.wait_for_load_state("networkidle", timeout=30000)
    human_delay("page_load")
    save_auth_state(context)
    print("登录完成！")


def search_keyword(page, keyword):
    """搜索关键词"""
    print(f"\n正在搜索: {keyword}")
    
    for _ in range(random.randint(1, 3)):
        random_mouse_move(page)
    
    human_delay("before_search")
    
    search_input = page.locator('input[type="search"], input[placeholder*="搜索"], input.search-input, #searchInput').first
    
    if not search_input.is_visible(timeout=5000):
        search_input = page.locator('input').filter(has_text="").first
    
    human_delay("before_click")
    human_type(page, search_input, keyword)
    human_delay("before_search")
    random_mouse_move(page)
    
    human_delay("before_click")
    search_input.press("Enter")
    print("已提交搜索，等待结果加载...")
    
    page.wait_for_load_state("networkidle", timeout=30000)
    human_delay("after_search")


def get_product_images(page):
    """获取搜索结果中的商品图片元素"""
    # 多种可能的商品图片选择器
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
            # 过滤掉太小的图片（可能是图标）
            valid_images = []
            for img in images:
                try:
                    box = img.bounding_box()
                    if box and box["width"] > 100 and box["height"] > 100:
                        valid_images.append(img)
                except Exception:
                    continue
            
            if len(valid_images) > 0:
                print(f"使用选择器 '{selector}' 找到 {len(valid_images)} 个商品图片")
                return valid_images
        except Exception:
            continue
    
    return []


def collect_product_urls(page, max_count):
    """收集搜索结果中的商品URL"""
    print(f"\n正在收集商品链接（最多{max_count}个）...")
    
    # 先滚动加载更多商品
    human_scroll(page, "down", times=3)
    page.evaluate("window.scrollTo(0, 0)")
    human_delay("page_load")
    
    product_urls = []
    
    # 尝试从图片的父元素获取链接
    images = get_product_images(page)
    
    for img in images:
        if len(product_urls) >= max_count:
            break
        try:
            # 尝试获取图片的父元素链接
            # 方法1: 图片本身可能被a标签包裹
            parent = img.locator("xpath=ancestor::a[1]")
            if parent.count() > 0:
                href = parent.first.get_attribute("href")
                if href and href not in product_urls:
                    if not href.startswith("http"):
                        href = "https://www.goofish.com" + href
                    product_urls.append(href)
                    continue
            
            # 方法2: 点击图片获取跳转URL（备用）
        except Exception:
            continue
    
    # 如果上面方法没获取到，尝试直接获取所有商品链接
    if len(product_urls) == 0:
        link_selectors = [
            'a[href*="/item/"]',
            'a[href*="item.goofish"]',
        ]
        for selector in link_selectors:
            try:
                links = page.locator(selector).all()
                for link in links:
                    if len(product_urls) >= max_count:
                        break
                    href = link.get_attribute("href")
                    if href and href not in product_urls:
                        if not href.startswith("http"):
                            href = "https://www.goofish.com" + href
                        product_urls.append(href)
            except Exception:
                continue
    
    print(f"收集到 {len(product_urls)} 个商品链接")
    return product_urls[:max_count]


def visit_product_and_screenshot(page, product_url, index):
    """访问商品详情页并截图"""
    ensure_dir(SCREENSHOTS_DIR)
    
    print(f"\n[{index}] 正在访问商品...")
    human_delay("between_products")
    
    try:
        page.goto(product_url, timeout=30000)
        page.wait_for_load_state("networkidle", timeout=20000)
        human_delay("page_load")
        
        # 模拟人类浏览
        for _ in range(random.randint(1, 2)):
            random_mouse_move(page)
        
        human_scroll(page, "down", times=1)
        page.evaluate("window.scrollTo(0, 0)")
        human_delay("before_screenshot")
        
        # 截图
        screenshot_path = f"{SCREENSHOTS_DIR}/product_{index}_{int(time.time())}.png"
        page.screenshot(path=screenshot_path, full_page=False)
        print(f"  截图已保存")
        
        return screenshot_path
    except Exception as e:
        print(f"  访问商品页面失败: {e}")
        return None


def click_product_and_screenshot(page, product_index, max_products):
    """点击商品图片进入详情页并截图"""
    ensure_dir(SCREENSHOTS_DIR)
    
    # 滚动到合适位置确保商品可见
    if product_index > 3:
        scroll_times = (product_index - 3) // 2 + 1
        human_scroll(page, "down", times=min(scroll_times, 3))
    
    # 重新获取商品图片列表，带重试
    images = []
    for retry in range(3):
        images = get_product_images(page)
        if len(images) > product_index:
            break
        print(f"  等待商品加载... (重试 {retry+1}/3)")
        page.mouse.wheel(0, 200)
        time.sleep(1)
        page.mouse.wheel(0, -200)
        time.sleep(2)
    
    if product_index >= len(images):
        print(f"  商品索引 {product_index} 超出范围（共 {len(images)} 个）")
        return None, None
    
    target_image = images[product_index]
    
    try:
        # 滚动到元素可见
        target_image.scroll_into_view_if_needed()
        human_delay("before_click")
        
        # 移动鼠标到图片位置
        box = target_image.bounding_box()
        if box:
            page.mouse.move(box["x"] + box["width"]/2, box["y"] + box["height"]/2)
            time.sleep(random.uniform(0.2, 0.5))
        
        # 点击图片
        target_image.click()
        print(f"  已点击商品图片")
        
        # 等待新页面加载
        page.wait_for_load_state("networkidle", timeout=20000)
        human_delay("page_load")
        
        # 获取当前URL作为商品链接
        product_url = page.url
        
        # 模拟人类浏览
        for _ in range(random.randint(1, 2)):
            random_mouse_move(page)
        
        human_scroll(page, "down", times=1)
        page.evaluate("window.scrollTo(0, 0)")
        human_delay("before_screenshot")
        
        # 截图
        screenshot_path = f"{SCREENSHOTS_DIR}/product_{product_index}_{int(time.time())}.png"
        page.screenshot(path=screenshot_path, full_page=False)
        print(f"  截图已保存")
        
        return screenshot_path, product_url
        
    except Exception as e:
        print(f"  点击商品失败: {e}")
        return None, None


def go_back_to_search(page, search_url):
    """返回搜索结果页"""
    human_delay("before_back")
    
    # 直接导航到保存的搜索URL，而不是用go_back
    page.goto(search_url)
    page.wait_for_load_state("networkidle", timeout=20000)
    human_delay("page_load")
    
    # 等待商品图片重新加载
    retry_count = 0
    while retry_count < 3:
        # 滚动一下触发加载
        page.mouse.wheel(0, 100)
        time.sleep(0.5)
        page.mouse.wheel(0, -100)
        time.sleep(1)
        
        # 检查是否有商品图片
        images = get_product_images(page)
        if len(images) > 0:
            print("  已返回搜索结果页")
            return True
        
        retry_count += 1
        print(f"  等待页面加载... (重试 {retry_count}/3)")
        time.sleep(2)
    
    print("  页面加载完成")
    return True


# ==================== 主流程 ====================

def main():
    # 获取搜索关键词
    keyword = input("请输入要搜索的关键词: ").strip()
    if not keyword:
        print("关键词不能为空！")
        return
    
    # 初始化OpenAI客户端
    print("\n初始化AI分析模块...")
    openai_client = init_openai_client()
    if not openai_client:
        return
    print("AI模块初始化成功")
    
    print("\n启动浏览器...")
    print("（已启用人类行为模拟，操作会有随机延迟）\n")
    
    # 统计
    recommended_products = load_recommended_products()
    stats = {"total": 0, "recommended": 0, "not_recommended": 0, "failed": 0}
    
    with sync_playwright() as p:
        auth_state = load_auth_state()
        
        browser = p.chromium.launch(
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context_options = {
            "viewport": {"width": 1366, "height": 768},
            "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        }
        
        if auth_state:
            print("检测到已保存的登录状态，正在加载...")
            context_options["storage_state"] = auth_state
        
        context = browser.new_context(**context_options)
        page = context.new_page()
        
        page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)
        
        # 访问闲鱼
        print(f"正在访问闲鱼: {XIANYU_URL}")
        page.goto(XIANYU_URL)
        page.wait_for_load_state("networkidle", timeout=30000)
        human_delay("page_load")
        
        for _ in range(random.randint(2, 4)):
            random_mouse_move(page)
            time.sleep(random.uniform(0.3, 0.7))
        
        # 检查登录
        if not check_login_status(page):
            wait_for_manual_login(page, context)
        else:
            print("已检测到登录状态")
            if not auth_state:
                save_auth_state(context)
        
        # 搜索
        search_keyword(page, keyword)
        
        # 收集商品链接
        product_urls = collect_product_urls(page, MAX_PRODUCTS)
        
        if not product_urls:
            print("\n未找到任何商品，请检查搜索关键词或页面结构")
            input("\n按回车键关闭浏览器...")
            browser.close()
            return
        
        # 逐个分析商品
        print(f"\n{'='*50}")
        print(f"开始分析 {len(product_urls)} 个商品")
        print(f"{'='*50}")
        
        for i, product_url in enumerate(product_urls):
            stats["total"] += 1
            
            # 访问商品并截图
            screenshot_path = visit_product_and_screenshot(page, product_url, i + 1)
            
            if not screenshot_path:
                stats["failed"] += 1
                continue
            
            # AI分析
            print(f"  正在AI分析...")
            result = analyze_product_with_gpt(openai_client, screenshot_path)
            is_recommended, reason = parse_analysis_result(result)
            
            # 删除截图
            try:
                os.remove(screenshot_path)
            except Exception:
                pass
            
            # 处理结果
            if is_recommended:
                stats["recommended"] += 1
                print(f"  ✓ 推荐 - {reason}")
                recommended_products.append({
                    "url": product_url,
                    "keyword": keyword,
                    "reason": reason,
                    "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                })
                save_recommended_products(recommended_products)
            else:
                stats["not_recommended"] += 1
                print(f"  ✗ 不推荐 - {reason}")
        
        # 打印统计
        print(f"\n{'='*50}")
        print("分析完成！统计结果：")
        print(f"  总计分析: {stats['total']} 个")
        print(f"  推荐: {stats['recommended']} 个")
        print(f"  不推荐: {stats['not_recommended']} 个")
        print(f"  失败: {stats['failed']} 个")
        print(f"\n推荐商品已保存到: {RESULTS_FILE}")
        print(f"{'='*50}")
        
        input("\n按回车键关闭浏览器...")
        browser.close()


if __name__ == "__main__":
    main()
