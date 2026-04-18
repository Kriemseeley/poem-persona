"""
风格分析模块
统计诗词的风格特征：豪放/婉约、用典密度、写实/浪漫等
"""
import re
import logging
from typing import Any

logger = logging.getLogger(__name__)

# ── 风格关键词词库 ────────────────────────────────────────────
HEROIC_WORDS = [
    "壮", "雄", "豪", "烈", "猛", "勇", "强", "霸", "威", "震",
    "剑", "戟", "矛", "弓", "箭", "铁", "钢", "烽", "烟", "战鼓",
    "铁骑", "金戈", "征", "战", "驰", "奔", "破", "斩", "杀", "伐",
    "功名", "报国", "沙场", "边关", "长城", "关山", "塞外", "大漠"
]

GENTLE_WORDS = [
    "柔", "软", "嫩", "细", "轻", "薄", "娇", "媚", "婉", "约",
    "绮", "罗", "锦", "绣", "香", "粉", "妆", "态", "闺", "帘",
    "蝶", "莺", "燕", "鹦", "花间", "月下", "春风", "夜雨", "相思",
    "断肠", "泪", "愁", "怨", "望", "盼", "思", "念", "恋", "情"
]

# 典故类词汇（用典密度）
ALLUSION_PATTERNS = [
    r"[《〈【].*?[》〉】]",           # 引用书名/古籍
    r"(昔|往|古|昔日|昔时|旧)",       # 追忆过去
    r"[A-Za-z\u4e00-\u9fa5]{2,4}(曰|云|言|道)：",  # 引用言论
]

# 典故意象词（历史人物、地名、事件）
ALLUSION_WORDS = [
    "周公", "孔子", "孟子", "屈原", "贾谊", "陶潜", "阮籍", "嵇康",
    "司马", "刘邦", "项羽", "汉武", "昭君", "西施", "貂蝉", "玄宗",
    "长安", "洛阳", "咸阳", "汴京", "金陵", "彭泽", "浔阳", "潇湘",
    "赤壁", "乌台", "黄州", "儋州", "零丁", "伶仃",
]

# 写实词汇（感觉型）
REALISTIC_WORDS = [
    "泥", "土", "粪", "锄", "耕", "稼", "穑", "禾", "稻", "麦",
    "桑", "蚕", "织", "布", "柴", "米", "油", "盐", "鸡", "犬",
    "炊", "煮", "食", "饮", "病", "医", "药", "民", "贫", "寒"
]

# 浪漫/想象词汇（直觉型）
ROMANTIC_WORDS = [
    "仙", "神", "龙", "凤", "鹏", "麒麟", "霓", "虹", "瑶", "琼",
    "玉", "珠", "宝", "光", "彩", "幻", "梦", "化", "飞升", "成仙",
    "蓬莱", "昆仑", "天宫", "月宫", "银河", "星辰", "宇宙", "洪荒"
]


def _count_words(text: str, word_list: list) -> int:
    """统计词列表中各词在文本中的出现总次数"""
    return sum(text.count(w) for w in word_list)


def _count_patterns(text: str, patterns: list) -> int:
    """统计正则模式的匹配次数"""
    count = 0
    for p in patterns:
        count += len(re.findall(p, text))
    return count


def analyze_style(poems: list[dict]) -> dict[str, Any]:
    """
    批量分析诗人风格特征
    返回：
      - heroic_score: 豪放指数（0-1）
      - gentle_score: 婉约指数（0-1）
      - style_label: 主要风格标签
      - allusion_density: 用典密度（每百字出典数）
      - realistic_score: 写实指数（0-1）
      - romantic_score: 浪漫/想象指数（0-1）
    """
    if not poems:
        return {}

    all_text = "\n".join(p.get("content", "") for p in poems)
    char_count = len(all_text) or 1

    heroic = _count_words(all_text, HEROIC_WORDS)
    gentle = _count_words(all_text, GENTLE_WORDS)
    allusions = _count_words(all_text, ALLUSION_WORDS) + _count_patterns(all_text, ALLUSION_PATTERNS)
    realistic = _count_words(all_text, REALISTIC_WORDS)
    romantic = _count_words(all_text, ROMANTIC_WORDS)

    def normalize(a: int, b: int) -> float:
        """将 a/(a+b) 归一化到 0-1"""
        if a + b == 0:
            return 0.5
        return round(a / (a + b), 4)

    heroic_score = normalize(heroic, gentle)
    realistic_score = normalize(realistic, romantic)

    # 风格标签
    if heroic_score > 0.6:
        style_label = "豪放"
    elif heroic_score < 0.4:
        style_label = "婉约"
    else:
        style_label = "兼融"

    return {
        "total_chars": char_count,
        "heroic_score": heroic_score,          # 高→豪放，低→婉约
        "style_label": style_label,
        "allusion_density": round(allusions / char_count * 100, 4),  # 每百字出典数
        "realistic_score": realistic_score,    # 高→写实(S)，低→浪漫(N)
        "romantic_score": round(1 - realistic_score, 4),
        "raw_counts": {
            "heroic": heroic,
            "gentle": gentle,
            "allusions": allusions,
            "realistic": realistic,
            "romantic": romantic,
        }
    }
