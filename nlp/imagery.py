"""
意象提取模块
基于人工整理的意象词典，统计诗词中各类意象的出现频率
意象分类对应 MBTI 维度的推断特征
"""
import re
import logging
from collections import defaultdict, Counter
from typing import Any

try:
    import jieba
    HAS_JIEBA = True
except ImportError:
    HAS_JIEBA = False
    logging.warning("jieba 未安装，将使用简单字符匹配")

logger = logging.getLogger(__name__)

# ──────────────────────────────────────────────────────────────────────────────
# 意象词典
# 分类设计说明（对应 MBTI 推断维度）：
#   social    → E/I：社交、群聚场景 vs 独处、隐逸
#   abstract  → S/N：抽象理念、哲思 vs 具象自然写实
#   emotion   → T/F：情感表达的强度
#   nature    → S/N：感觉型具象意象
#   action    → J/P：行动/规划 vs 随性/漂泊
#   dark      → 悲观倾向（辅助情感分析）
#   bright    → 乐观倾向（辅助情感分析）
# ──────────────────────────────────────────────────────────────────────────────
IMAGERY_DICT = {
    # 社交 / 外向场景（支持 E 维度）
    "social": [
        "宴", "酒", "歌", "舞", "宾", "客", "友", "朋", "伴", "侣", "会",
        "聚", "欢", "筵", "觥", "觞", "杯", "饮", "共", "同", "相携",
        "樽", "饯", "送别", "相逢", "邂逅", "市", "城", "都", "京", "闹",
        "游", "逛", "狂", "嬉", "笑", "谈", "论", "吟", "唱"
    ],
    # 独处 / 内向场景（支持 I 维度）
    "solitary": [
        "独", "孤", "寂", "静", "幽", "隐", "茅", "柴门", "闭", "关",
        "深山", "空山", "一人", "无人", "冷", "僻", "禅", "庵", "寺",
        "洞", "岩", "泉", "松", "竹", "梅", "清", "淡", "简", "素"
    ],
    # 抽象思辨（支持 N 维度）
    "abstract": [
        "道", "理", "法", "义", "志", "心", "性", "命", "神", "魂",
        "虚", "无", "空", "玄", "化", "变", "永", "恒", "天地", "宇宙",
        "阴阳", "乾坤", "造化", "自然", "本", "源", "真", "假", "梦",
        "幻", "境", "悟", "悟道", "超", "脱", "仙", "佛"
    ],
    # 具象自然写实（支持 S 维度）
    "nature_concrete": [
        "山", "水", "河", "湖", "海", "溪", "雨", "雪", "风", "云",
        "日", "月", "星", "花", "草", "树", "柳", "桃", "荷", "菊",
        "鸟", "雁", "燕", "鹤", "鱼", "虫", "蝉", "蛙", "牛", "马",
        "田", "野", "村", "径", "石", "岩", "峰", "谷"
    ],
    # 情感类（支持 F 维度）
    "emotion": [
        "情", "爱", "恨", "怨", "思", "念", "愁", "悲", "泪", "哭",
        "离", "别", "相思", "断肠", "伤", "痛", "苦", "怜", "惜",
        "恋", "暖", "柔", "温", "心", "魂", "情意", "深情", "多情"
    ],
    # 理性分析（支持 T 维度）
    "rational": [
        "论", "析", "辨", "策", "谋", "计", "法", "制", "规", "律",
        "史", "事", "功", "业", "名", "利", "战", "兵", "政", "治",
        "纲", "纪", "礼", "义", "廉", "耻", "忠", "孝", "节", "信"
    ],
    # 行动 / 抱负（支持 J 维度）
    "action_driven": [
        "征", "战", "功", "业", "志", "雄", "壮", "勇", "进", "取",
        "奋", "拼", "立", "建", "成", "就", "报", "效", "复", "兴",
        "救", "护", "守", "卫", "驱", "逐", "斩", "破", "胜", "凯"
    ],
    # 随性 / 漂泊（支持 P 维度）
    "wandering": [
        "浪", "游", "漫", "飘", "随", "任", "逍遥", "自在", "无拘",
        "流", "转", "归", "去", "来", "往", "行", "旅", "客", "异乡",
        "他乡", "漂泊", "天涯", "海角", "四方", "云游", "放", "纵"
    ],
    # 悲观意象
    "dark": [
        "死", "亡", "殇", "冢", "墓", "哀", "衰", "败", "残", "枯",
        "落", "零", "断", "碎", "空", "虚", "冷", "寒", "霜", "冰",
        "黑", "暗", "夜", "影", "鬼", "魂", "血", "泪", "苦", "难"
    ],
    # 乐观意象
    "bright": [
        "春", "艳", "荣", "盛", "丰", "乐", "喜", "欢", "笑", "暖",
        "光", "明", "晴", "彩", "美", "好", "香", "甜", "吉", "祥",
        "新", "生", "旺", "茂", "盛", "满", "圆", "全", "福", "寿"
    ],
}


def extract_imagery(text: str) -> dict[str, int]:
    """
    从文本中提取各类意象的出现次数
    返回：{"social": 3, "solitary": 5, ...}
    """
    result = defaultdict(int)
    for category, words in IMAGERY_DICT.items():
        for word in words:
            result[category] += text.count(word)
    return dict(result)


def analyze_poet_imagery(poems: list[dict]) -> dict[str, Any]:
    """
    批量分析诗人所有作品的意象分布
    返回：
      - total_imagery_counts: 各类意象总出现次数
      - imagery_ratios: 各类意象占总意象的比例
      - top_imagery_words: 出现最多的具体意象词 Top 15
      - e_i_ratio: 外向/内向意象比（E倾向 > 1）
      - s_n_ratio: 感觉/直觉意象比
      - t_f_ratio: 理性/情感意象比
      - j_p_ratio: 行动/漂泊意象比
    """
    if not poems:
        return {}

    all_text = "\n".join(p.get("content", "") for p in poems)
    total_imagery = extract_imagery(all_text)

    # 计算各维度比例
    def ratio(a_key: str, b_key: str) -> float:
        a = total_imagery.get(a_key, 0)
        b = total_imagery.get(b_key, 0)
        if a + b == 0:
            return 0.5
        return round(a / (a + b), 4)

    # 提取高频具体意象词（Top 15）
    word_freq: Counter = Counter()
    for category, words in IMAGERY_DICT.items():
        for word in words:
            count = all_text.count(word)
            if count > 0:
                word_freq[word] += count
    top_words = [{"word": w, "count": c} for w, c in word_freq.most_common(15)]

    # 各类意象总数
    total_count = sum(total_imagery.values()) or 1

    return {
        "total_poems": len(poems),
        "total_imagery_counts": total_imagery,
        "imagery_ratios": {
            k: round(v / total_count, 4) for k, v in total_imagery.items()
        },
        "top_imagery_words": top_words,
        # MBTI 维度推断比例（0=绝对I/S/T/J，1=绝对E/N/F/P）
        "mbti_indicators": {
            "E_score": ratio("social", "solitary"),    # 高→E
            "N_score": ratio("abstract", "nature_concrete"),  # 高→N
            "F_score": ratio("emotion", "rational"),   # 高→F
            "P_score": ratio("wandering", "action_driven"),   # 高→P
        },
        "dark_bright_ratio": ratio("bright", "dark"),  # 1=极乐观，0=极悲观
    }
