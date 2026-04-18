"""
NLP 特征提取统一管线
整合情感分析、意象提取、风格分析，输出完整的诗人 NLP 特征
"""
import json
import logging
import sys
from pathlib import Path
from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import RAW_DIR, FEATURES_DIR
from nlp.sentiment import analyze_poet_sentiment
from nlp.imagery import analyze_poet_imagery
from nlp.style import analyze_style

logger = logging.getLogger(__name__)


def extract_features(poet_id: str, poems: list[dict]) -> dict:
    """
    对单个诗人的作品列表提取全部 NLP 特征
    返回结构化特征字典
    """
    logger.info(f"提取特征：{poet_id}（{len(poems)} 首诗）")

    sentiment_features = analyze_poet_sentiment(poems)
    imagery_features = analyze_poet_imagery(poems)
    style_features = analyze_style(poems)

    return {
        "poet_id": poet_id,
        "poem_count": len(poems),
        "sentiment": sentiment_features,
        "imagery": imagery_features,
        "style": style_features,
        # 综合 MBTI 倾向指标（汇总方便 LLM 读取）
        "mbti_raw_indicators": _combine_mbti_indicators(
            imagery_features, style_features, sentiment_features
        ),
    }


def _combine_mbti_indicators(
    imagery: dict, style: dict, sentiment: dict
) -> dict:
    """
    综合意象和风格特征，生成 MBTI 四个维度的粗略倾向分数
    各维度 0-1，> 0.5 表示倾向第一个字母（E/N/F/P）
    """
    mbti_from_imagery = imagery.get("mbti_indicators", {})

    # E/I：意象比例 + 风格豪放/婉约（豪放→外向）
    e_score_raw = [
        mbti_from_imagery.get("E_score", 0.5),
        style.get("heroic_score", 0.5),
    ]
    e_score = round(sum(e_score_raw) / len(e_score_raw), 4)

    # S/N：意象比例 + 写实/浪漫
    n_score_raw = [
        mbti_from_imagery.get("N_score", 0.5),
        style.get("romantic_score", 0.5),
    ]
    n_score = round(sum(n_score_raw) / len(n_score_raw), 4)

    # T/F：意象比例 + 情感波动性
    volatility = sentiment.get("emotional_volatility", 0.3)
    f_from_volatility = min(volatility * 2, 1.0)  # 高波动→高 F
    f_score_raw = [
        mbti_from_imagery.get("F_score", 0.5),
        f_from_volatility,
    ]
    f_score = round(sum(f_score_raw) / len(f_score_raw), 4)

    # J/P：意象比例（漂泊 vs 行动）
    p_score = round(mbti_from_imagery.get("P_score", 0.5), 4)

    return {
        "E_vs_I": e_score,   # >0.5 → E，<0.5 → I
        "N_vs_S": n_score,   # >0.5 → N，<0.5 → S
        "F_vs_T": f_score,   # >0.5 → F，<0.5 → T
        "P_vs_J": p_score,   # >0.5 → P，<0.5 → J
        "interpretation": {
            "EI": "E" if e_score > 0.5 else "I",
            "NS": "N" if n_score > 0.5 else "S",
            "FT": "F" if f_score > 0.5 else "T",
            "PJ": "P" if p_score > 0.5 else "J",
            "preliminary_mbti": (
                ("E" if e_score > 0.5 else "I") +
                ("N" if n_score > 0.5 else "S") +
                ("F" if f_score > 0.5 else "T") +
                ("P" if p_score > 0.5 else "J")
            )
        }
    }


def run_pipeline(poet_id: str, force: bool = False) -> dict | None:
    """
    运行单个诗人的完整 NLP 管线
    先从 raw/ 读取数据，结果保存到 features/
    force=True 时强制重新计算（忽略缓存）
    """
    output_file = FEATURES_DIR / f"{poet_id}_features.json"

    if output_file.exists() and not force:
        logger.debug(f"[跳过] {poet_id} 特征已存在")
        with open(output_file, encoding="utf-8") as f:
            return json.load(f)

    poems_file = RAW_DIR / "poems" / f"{poet_id}_poems.json"
    if not poems_file.exists():
        logger.warning(f"[警告] 找不到诗词文件：{poems_file}")
        return None

    with open(poems_file, encoding="utf-8") as f:
        data = json.load(f)
    poems = data.get("poems", [])

    features = extract_features(poet_id, poems)

    FEATURES_DIR.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(features, f, ensure_ascii=False, indent=2)

    logger.info(f"[完成] 特征已保存：{output_file.name}")
    return features


def run_pipeline_batch(poet_ids: list[str], force: bool = False) -> dict:
    """
    批量运行 NLP 管线
    返回：{"success": [...], "failed": [...]}
    """
    success, failed = [], []
    for pid in tqdm(poet_ids, desc="NLP 特征提取"):
        result = run_pipeline(pid, force=force)
        if result:
            success.append(pid)
        else:
            failed.append(pid)
    logger.info(f"✅ 成功：{len(success)} | ❌ 失败：{len(failed)}")
    return {"success": success, "failed": failed}
