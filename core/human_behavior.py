"""
人类行为模拟模块
模拟真人操作延迟、打字、滚动、鼠标移动，防止被平台检测
"""
import random
import time

from config import DELAY_CONFIG


def human_delay(delay_type):
    """模拟人类操作延迟"""
    min_delay, max_delay = DELAY_CONFIG.get(delay_type, (0.5, 1.0))
    delay = random.uniform(min_delay, max_delay)
    time.sleep(delay)
    return delay


def human_type(page, element, text):
    """模拟人类打字，每个字符之间有随机延迟"""
    human_delay("before_type")
    element.click()
    human_delay("after_click")

    for char in text:
        element.type(char, delay=0)
        min_interval, max_interval = DELAY_CONFIG["typing_interval"]
        time.sleep(random.uniform(min_interval, max_interval))
        # 偶尔有更长的停顿（模拟思考）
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
    """随机移动鼠标，模拟人类浏览行为"""
    viewport = page.viewport_size
    if viewport:
        x = random.randint(100, viewport["width"] - 100)
        y = random.randint(100, viewport["height"] - 100)
        page.mouse.move(x, y)
        time.sleep(random.uniform(0.1, 0.3))
