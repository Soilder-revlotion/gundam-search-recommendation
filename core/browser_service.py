"""
浏览器服务模块
封装Playwright浏览器操作，提供统一接口，管理多平台登录状态
"""
import json
import os

from config import AUTH_FILE_XIANYU, AUTH_FILE_TAOBAO, DATA_DIR


# 平台对应的登录状态文件
AUTH_FILES = {
    "xianyu": AUTH_FILE_XIANYU,
    "taobao": AUTH_FILE_TAOBAO,
}


class BrowserService:
    def __init__(self):
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def initialize(self, playwright_instance, platform="xianyu"):
        """初始化浏览器"""
        self.playwright = playwright_instance

        self.browser = self.playwright.chromium.launch(
            headless=False,
            args=["--disable-blink-features=AutomationControlled"],
        )

        # 加载登录状态
        auth_state = self.load_auth_state(platform)

        context_options = {
            "viewport": {"width": 1366, "height": 768},
            "user_agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        }

        if auth_state:
            print("检测到已保存的登录状态，正在加载...")
            context_options["storage_state"] = auth_state

        self.context = self.browser.new_context(**context_options)
        self.page = self.context.new_page()

        # 注入脚本隐藏自动化特征
        self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => undefined
            });
        """)

        return self.page

    def load_auth_state(self, platform):
        """加载指定平台的登录状态"""
        auth_file = AUTH_FILES.get(platform)
        if auth_file and os.path.exists(auth_file):
            try:
                with open(auth_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                print(f"{platform} 登录状态文件损坏，将重新登录")
                return None
        return None

    def save_auth_state(self, platform):
        """保存当前登录状态到文件"""
        os.makedirs(DATA_DIR, exist_ok=True)
        auth_file = AUTH_FILES.get(platform)
        if auth_file and self.context:
            storage = self.context.storage_state()
            with open(auth_file, "w", encoding="utf-8") as f:
                json.dump(storage, f, ensure_ascii=False, indent=2)
            print(f"登录状态已保存到 {auth_file}")

    def close(self):
        """关闭浏览器"""
        if self.browser:
            self.browser.close()
            self.browser = None
            self.context = None
            self.page = None
