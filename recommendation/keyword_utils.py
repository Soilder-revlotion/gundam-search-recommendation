"""
关键词归一化与拼音模糊匹配工具
解决搜索关键词和模型名称的同音字、大小写、空格、全角半角等差异
"""
import re
import unicodedata
from collections import defaultdict

try:
    from pypinyin import lazy_pinyin, Style
    _HAS_PYPINYIN = True
except ImportError:
    _HAS_PYPINYIN = False

# 中文字符范围
_CHINESE_RE = re.compile(r'[\u4e00-\u9fff]')


def normalize_keyword(kw):
    """关键词归一化：全角转半角、去空格、转小写"""
    if not kw:
        return ""
    # NFKC 统一全角→半角、兼容字符标准化
    text = unicodedata.normalize('NFKC', kw)
    # 去除所有空白字符
    text = re.sub(r'\s+', '', text)
    # 转小写
    text = text.lower()
    return text


def keyword_to_pinyin_key(kw):
    """将关键词转为拼音键，用于模糊匹配比较
    
    中文字符转为完整拼音，其余字符保留。
    示例:
        "万代rg元祖2.0" → "wandairgyuanzu2.0"
        "万代rg元组2.0" → "wandairgyuanzu2.0"  (相同!)
        "RG高达"        → "rggaoda"
    """
    text = normalize_keyword(kw)
    if not text:
        return ""

    if not _HAS_PYPINYIN:
        # 降级：仅返回归一化结果（不转拼音）
        return text

    parts = []
    i = 0
    while i < len(text):
        ch = text[i]
        if _CHINESE_RE.match(ch):
            # 中文字符：转拼音
            py = lazy_pinyin(ch, style=Style.NORMAL)
            parts.append(py[0] if py else ch)
        else:
            # 非中文字符：直接保留
            parts.append(ch)
        i += 1

    return ''.join(parts)


def build_pinyin_groups(keywords):
    """将关键词列表按拼音键分组
    
    返回: {pinyin_key: [original_keyword1, original_keyword2, ...]}
    示例: {"wandairgyuanzu2.0": ["万代rg元祖2.0", "万代RG元组2.0"]}
    """
    groups = defaultdict(list)
    for kw in keywords:
        if not kw:
            continue
        pk = keyword_to_pinyin_key(kw)
        if pk and kw not in groups[pk]:
            groups[pk].append(kw)
    return dict(groups)
