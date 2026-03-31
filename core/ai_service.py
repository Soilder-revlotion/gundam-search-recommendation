"""
AI服务模块
封装阿里云百炼API调用，支持商品分析、标签生成、颜值评分
"""
import base64
import json
import time

from openai import OpenAI

from config import OPENAI_API_KEY, OPENAI_BASE_URL, AI_MODEL, AI_MODEL_TEXT


class AIService:
    def __init__(self):
        api_key = OPENAI_API_KEY
        if not api_key:
            raise ValueError("未配置API Key，请在config.py或环境变量中设置")

        kwargs = {"api_key": api_key}
        if OPENAI_BASE_URL:
            kwargs["base_url"] = OPENAI_BASE_URL

        self.client = OpenAI(**kwargs)
        self.vision_model = AI_MODEL
        self.text_model = AI_MODEL_TEXT

    @staticmethod
    def _encode_image(image_path):
        """图片转base64"""
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def _call_with_retry(self, call_fn, max_retries=3):
        """带重试的API调用"""
        for attempt in range(max_retries):
            try:
                return call_fn()
            except Exception as e:
                if attempt < max_retries - 1:
                    wait = 2 ** attempt
                    print(f"  API调用失败，{wait}秒后重试... ({e})")
                    time.sleep(wait)
                else:
                    print(f"  API调用最终失败: {e}")
                    return None

    def analyze_product(self, screenshot_path, prompt):
        """分析商品截图，返回推荐/不推荐结果"""
        base64_image = self._encode_image(screenshot_path)

        def call():
            response = self.client.chat.completions.create(
                model=self.vision_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{base64_image}"
                                },
                            },
                        ],
                    }
                ],
                max_tokens=100,
            )
            return response.choices[0].message.content.strip()

        return self._call_with_retry(call)

    def generate_tags(self, title, keyword=""):
        """根据商品标题和搜索关键词生成标签"""
        from config import PROMPT_TAGGING
        # 组合标题和关键词提供更多信息
        info = title if title else ""
        if keyword:
            info = f"{keyword} {info}".strip()
        if not info:
            return {"series": "", "model": "", "type": "", "grade": ""}

        prompt = PROMPT_TAGGING.format(title=info)

        def call():
            response = self.client.chat.completions.create(
                model=self.text_model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=200,
            )
            text = response.choices[0].message.content.strip()
            # 提取JSON部分
            if "```" in text:
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
                text = text.strip()
            return json.loads(text)

        result = self._call_with_retry(call)
        if result and isinstance(result, dict):
            return {
                "series": result.get("series", ""),
                "model": result.get("model", ""),
                "type": result.get("type", ""),
                "grade": result.get("grade", ""),
            }
        return {"series": "", "model": "", "type": "", "grade": ""}

    def rate_product(self, screenshot_path):
        """对商品进行颜值和素质评分"""
        from config import PROMPT_SCORING
        base64_image = self._encode_image(screenshot_path)

        def call():
            response = self.client.chat.completions.create(
                model=self.vision_model,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": PROMPT_SCORING},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/png;base64,{base64_image}"
                                },
                            },
                        ],
                    }
                ],
                max_tokens=100,
            )
            text = response.choices[0].message.content.strip()
            if "```" in text:
                text = text.split("```")[1]
                if text.startswith("json"):
                    text = text[4:]
                text = text.strip()
            return json.loads(text)

        result = self._call_with_retry(call)
        if result and isinstance(result, dict):
            return {
                "appearance": min(5.0, max(0.0, float(result.get("appearance", 0)))),
                "quality": min(5.0, max(0.0, float(result.get("quality", 0)))),
            }
        return {"appearance": 0.0, "quality": 0.0}

    @staticmethod
    def parse_analysis_result(result):
        """解析商品分析结果，返回 (is_recommended: bool, reason: str)"""
        if not result:
            return False, "分析失败"

        result = result.strip()
        if result.startswith("推荐") and not result.startswith("不推荐"):
            parts = result.split("|", 1)
            reason = parts[1].strip() if len(parts) > 1 else ""
            return True, reason
        elif result.startswith("不推荐"):
            parts = result.split("|", 1)
            reason = parts[1].strip() if len(parts) > 1 else ""
            return False, reason
        else:
            if "推荐" in result and "不推荐" not in result:
                return True, result[:30]
            return False, result[:30]
