"""CNIPA 尼斯分类标准预设、官费核算、可注册性启发式初筛与近似检索词生成。

纯 Python 标准库实现，兼容 Python 3.9+。
"""

from __future__ import annotations

import re
from typing import Any

# 中国商标网电子申请官费标准（单位：人民币元）
BASE_FEE_PER_CLASS = 270
INCLUDED_ITEMS_PER_CLASS = 10
EXTRA_ITEM_FEE = 27

NICE_CLASSES: dict[int, dict[str, Any]] = {
    9: {
        "name": "科学仪器 / 软件与移动应用",
        "core_groups": ["0901", "0907"],
        "items": [
            ("0901", "可下载的手机应用软件"),
            ("0901", "已录制的计算机程序"),
            ("0901", "可下载的计算机应用软件"),
            ("0901", "已录制的计算机操作程序"),
            ("0901", "计算机软件（已录制）"),
            ("0901", "可下载的计算机程序"),
            ("0901", "可下载的电子出版物"),
            ("0901", "数据处理设备"),
            ("0907", "智能手机用壳"),
            ("0901", "智能手表（数据处理）"),
        ],
    },
    42: {
        "name": "科学技术服务 / 软件开发与 SaaS",
        "core_groups": ["4220"],
        "items": [
            ("4220", "计算机软件设计"),
            ("4220", "计算机软件更新"),
            ("4220", "计算机软件维护"),
            ("4220", "软件即服务（SaaS）"),
            ("4220", "云计算"),
            ("4220", "平台即服务（PaaS）"),
            ("4220", "电子数据存储"),
            ("4220", "通过网站提供计算机技术和编程信息"),
            ("4220", "计算机编程"),
            ("4220", "人工智能技术咨询"),
        ],
    },
    35: {
        "name": "广告销售 / 商业经营与电商平台",
        "core_groups": ["3501", "3502", "3503", "3506"],
        "items": [
            ("3501", "广告"),
            ("3501", "在线广告"),
            ("3502", "商业管理辅助"),
            ("3503", "市场营销"),
            ("3503", "为商品和服务的买卖双方提供在线市场"),
            ("3503", "替他人推销"),
            ("3502", "商业信息代理"),
            ("3506", "计算机数据库信息系统化"),
            ("3501", "为零售目的在通信媒体上展示商品"),
            ("3502", "商业专业咨询"),
        ],
    },
    38: {
        "name": "电信 / 信息传送与通信服务",
        "core_groups": ["3801", "3802"],
        "items": [
            ("3802", "信息传送"),
            ("3802", "计算机辅助信息和图像传送"),
            ("3802", "提供互联网聊天室"),
            ("3802", "提供在线论坛"),
            ("3802", "电子公告牌服务（通信服务）"),
            ("3802", "数据流传输"),
            ("3802", "数字文件传送"),
            ("3802", "提供全球计算机网络用户接入服务"),
            ("3801", "无线广播"),
            ("3802", "电子邮件传输"),
        ],
    },
    41: {
        "name": "教育娱乐 / 在线出版与数字内容",
        "core_groups": ["4101", "4102", "4104", "4105"],
        "items": [
            ("4101", "教育"),
            ("4101", "培训"),
            ("4102", "安排和组织专题研讨会"),
            ("4105", "提供不可下载的在线电子出版物"),
            ("4105", "电子书籍和杂志的在线出版"),
            ("4105", "提供不可下载的在线视频"),
            ("4105", "娱乐服务"),
            ("4104", "书籍出版"),
            ("4105", "摄影报道"),
            ("4102", "组织文化或教育展览"),
        ],
    },
    16: {
        "name": "办公用品 / 印刷品与文创周边",
        "core_groups": ["1601", "1605", "1606", "1611"],
        "items": [
            ("1605", "笔记本"),
            ("1605", "日历"),
            ("1605", "笔记本或绘图本"),
            ("1606", "印刷出版物"),
            ("1606", "书籍"),
            ("1607", "图画"),
            ("1611", "文具"),
            ("1611", "贴纸（文具）"),
            ("1605", "便笺本"),
            ("1609", "包装纸"),
        ],
    },
    25: {
        "name": "服装鞋帽 / 品牌周边服饰",
        "core_groups": ["2501", "2507", "2508"],
        "items": [
            ("2501", "服装"),
            ("2501", "T恤衫"),
            ("2501", "卫衣"),
            ("2501", "外套"),
            ("2507", "鞋"),
            ("2508", "帽"),
            ("2509", "袜"),
            ("2510", "手套（服装）"),
            ("2511", "围巾"),
            ("2501", "睡衣"),
        ],
    },
}

INDUSTRY_PRESETS: dict[str, dict[str, Any]] = {
    "app": {
        "label": "独立 App / 移动应用矩阵",
        "core_classes": [9, 42],
        "defense_classes": [35, 38],
        "scope_hint": "软件开发、信息技术咨询服务、计算机系统服务、电子产品销售",
    },
    "saas": {
        "label": "SaaS / Web 工具与云服务",
        "core_classes": [42, 9],
        "defense_classes": [35, 38],
        "scope_hint": "软件开发、信息系统集成服务、云计算服务、互联网数据服务",
    },
    "ai": {
        "label": "AI 应用 / 大模型与智能体",
        "core_classes": [9, 42],
        "defense_classes": [35, 41],
        "scope_hint": "人工智能应用软件开发、人工智能基础软件开发、数据处理服务",
    },
    "ecommerce": {
        "label": "电商零售 / 线上品牌",
        "core_classes": [35],
        "defense_classes": [9, 42],
        "scope_hint": "互联网销售、市场营销策划、广告设计代理",
    },
    "content": {
        "label": "内容媒体 / 知识付费 / 出版",
        "core_classes": [41, 9],
        "defense_classes": [35, 42],
        "scope_hint": "文化艺术交流活动组织、信息咨询服务、数字内容制作服务",
    },
    "hardware": {
        "label": "智能硬件 / 消费电子",
        "core_classes": [9],
        "defense_classes": [42, 35],
        "scope_hint": "电子产品销售、智能家庭消费设备销售、软件开发",
    },
}

# 常见弱显著/描述性高频词根（用于启发式风险提示，不构成法定结论）
DESCRIPTIVE_CJK = {
    "记账", "账本", "记账本", "日历", "天气", "天气预报", "日记", "日记本", "手账", "待办", "清单", "待办清单", "打卡",
    "专注", "番茄", "计时", "倒计时", "倒数日", "翻译", "清理", "扫描",
    "计算器", "笔记", "备忘录", "习惯", "免费", "极速", "智能", "工具",
}
DESCRIPTIVE_LATIN = {
    "app", "pro", "ai", "plus", "max", "cloud", "note", "notes", "todo",
    "timer", "weather", "diary", "tracker", "counter", "widget",
}
DESCRIPTIVE_WORDS = DESCRIPTIVE_CJK | DESCRIPTIVE_LATIN

FORBIDDEN_HINTS = {
    "中国", "中华", "国家", "中央", "全国", "国际", "官方", "央行", "军用",
    "北京", "上海", "广州", "深圳", "杭州", "成都", "南京", "武汉", "苏州",
    "第一", "顶级", "极品", "最强", "唯一",
}

VOWELS = "aeiou"
CONFUSABLE_LETTERS = {
    "i": ["l", "y", "e"],
    "l": ["i", "1"],
    "o": ["0", "u", "a"],
    "u": ["v", "o", "a"],
    "v": ["u", "w"],
    "c": ["k", "s"],
    "k": ["c", "q"],
    "y": ["i", "j"],
}


def calculate_fee(num_marks: int, classes: list[int], items_per_class: int = 10) -> dict[str, int]:
    """核算 CNIPA 电子申请官费。"""
    extra = max(0, items_per_class - INCLUDED_ITEMS_PER_CLASS)
    per_filing = BASE_FEE_PER_CLASS + extra * EXTRA_ITEM_FEE
    total_filings = num_marks * len(classes)
    return {
        "num_marks": num_marks,
        "num_classes": len(classes),
        "items_per_class": items_per_class,
        "per_filing_cny": per_filing,
        "total_filings": total_filings,
        "total_cny": total_filings * per_filing,
    }


def classify_script(text: str) -> str:
    has_cjk = bool(re.search(r"[\u4e00-\u9fff]", text))
    has_latin = bool(re.search(r"[A-Za-z]", text))
    has_digit = bool(re.search(r"[0-9]", text))
    if has_cjk and has_latin:
        return "mixed"
    if has_cjk:
        return "chinese"
    if has_latin:
        return "latin"
    if has_digit:
        return "digit"
    return "other"


def _match_descriptive_words(clean: str) -> list[str]:
    low = clean.lower()
    matched: list[str] = []
    for w in DESCRIPTIVE_CJK:
        if w in clean:
            matched.append(w)
    # 英文描述词按完整词边界匹配，避免把 SAILOR(ai)/HAPPY(app)/APPROVE(pro) 误判为描述词
    tokens = re.findall(r"[a-z]+", low)
    for w in DESCRIPTIVE_LATIN:
        if w in tokens:
            matched.append(w)
        elif len(w) >= 4 and low.endswith(w) and len(low) > len(w):
            matched.append(w)
    return sorted(set(matched))


def preexam_mark(text: str, classes: list[int] | None = None) -> dict[str, Any]:
    """对单个候选商标名做启发式可注册性初筛（返回风险级别与提示列表）。"""
    clean = text.strip()
    script = classify_script(clean)
    warnings: list[str] = []
    tips: list[str] = []
    risk = "low"  # low / medium / high

    if not clean:
        return {"mark": text, "script": "empty", "risk": "high", "warnings": ["商标名称为空"], "tips": []}

    low = clean.lower()

    # 1. 绝对条款预警（第 10 条）
    for word in sorted(FORBIDDEN_HINTS):
        if word in clean:
            warnings.append(f"包含疑似禁注/地名/夸大词「{word}」（《商标法》第 10 条高风险）")
            risk = "high"

    # 2. 混合语种拆分提醒
    if script == "mixed":
        warnings.append("包含中英文混排：强烈建议将中文与英文拆分为两件独立申请，避免任一部分近似导致整件驳回")
        if risk == "low":
            risk = "medium"

    # 3. 长度与显著性预警（第 11 条 & 热门类别拥挤度）
    if script == "latin":
        letters = re.sub(r"[^A-Za-z]", "", clean)
        if len(letters) <= 2:
            warnings.append("纯 1~2 位英文字母通常因缺乏显著性被驳回（第 11 条）")
            risk = "high"
        elif len(letters) <= 4:
            warnings.append(f"短英文词（{len(letters)} 字母）在热门类别极度拥挤，在先撞车概率高，务必先深度查重")
            if risk == "low":
                risk = "medium"
        else:
            tips.append(f"英文词「{clean}」长度适中（{len(letters)} 字母），若为自造词则显著性高、过审率较好")
    elif script == "chinese":
        cjk_only = re.sub(r"\s+", "", clean)
        if len(cjk_only) == 1:
            warnings.append("单字中文商标通常因缺乏显著性或极易冲突而被驳回（第 11 条高风险）")
            risk = "high"
        elif len(cjk_only) == 2:
            warnings.append("2 字中文词在热门类别（如第 9/35/42 类）撞车率极高，务必逐字排查近似")
            if risk == "low":
                risk = "medium"
        elif len(cjk_only) >= 4:
            tips.append(f"4 字及以上中文词「{clean}」相对更容易避开完全重名，但仍需排查前后 2–3 字子串近似")

    # 4. 描述性词根提醒
    matched_desc = _match_descriptive_words(clean)
    if matched_desc:
        joined = "、".join(matched_desc)
        if low in DESCRIPTIVE_WORDS or clean in DESCRIPTIVE_CJK:
            warnings.append(f"「{clean}」本身高度接近行业通用/描述词（{joined}），缺乏显著性驳回风险极高")
            risk = "high"
        else:
            warnings.append(f"包含行业常用描述词根（{joined}），显著性主要依赖其余独创部分，需重点检索独创词部分")
            if risk == "low":
                risk = "medium"

    if not warnings:
        target_groups: list[str] = []
        for cls in classes or [9, 42]:
            for g in NICE_CLASSES.get(cls, {}).get("core_groups", []):
                if g not in target_groups:
                    target_groups.append(g)
        group_hint = " / ".join(target_groups) if target_groups else "对应类似群"
        tips.append(f"初筛未见明显禁用或弱显著特征，可直接进入中国商标网 {group_hint} 群组近似检索")

    return {
        "mark": clean,
        "script": script,
        "risk": risk,
        "warnings": warnings,
        "tips": tips,
    }


def similarity_queries(text: str) -> list[str]:
    """生成用于中国商标网（wcjs.sbj.cnipa.gov.cn）人工核验的近似检索词列表。"""
    clean = text.strip()
    if not clean:
        return []
    queries: list[str] = [clean]
    script = classify_script(clean)

    if script == "chinese":
        # 提取 2 字与 3 字滑动窗口子串（中国商标局高频审查「包含」与「首尾重合」）
        n = len(clean)
        for win in (2, 3):
            if n > win:
                for i in range(n - win + 1):
                    sub = clean[i : i + win]
                    if sub not in queries:
                        queries.append(sub)
        # 去掉常见后缀「记/宝/通/星/云/喵/鸭/猪/豚/本」再查核心词
        if n >= 3 and clean[-1] in "记本宝通星云助手猫狗豚":
            stem = clean[:-1]
            if stem not in queries:
                queries.append(stem)
    elif script == "latin":
        low = clean.lower()
        upper = clean.upper()
        if upper not in queries:
            queries.append(upper)
        # 1) 末位元音替换（如 KOVA -> KOVE / KOVI / KOVO / KOVU）
        if len(low) >= 4 and low[-1] in VOWELS:
            for v in VOWELS:
                cand = (low[:-1] + v).upper()
                if cand not in queries:
                    queries.append(cand)
        # 2) 形近字母替换（例如 i<->y, u<->v, o<->u）
        for idx, ch in enumerate(low):
            for alt in CONFUSABLE_LETTERS.get(ch, []):
                cand = (low[:idx] + alt + low[idx + 1 :]).upper()
                if cand not in queries and len(queries) < 14:
                    queries.append(cand)
        # 3) 前缀子串（查包含型近似）
        if len(low) >= 5:
            prefix = low[:-1].upper()
            if prefix not in queries:
                queries.append(prefix)
    else:
        # 混合词：分别拆出中文与英文部分查重
        cjk = "".join(re.findall(r"[\u4e00-\u9fff]+", clean))
        lat = "".join(re.findall(r"[A-Za-z]+", clean))
        for part in (cjk, lat):
            if part and part not in queries:
                queries.append(part)

    return queries[:15]
