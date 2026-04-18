"""
NLP 情感分析模块
基于 SnowNLP 对古诗词进行情感分析
注意：SnowNLP 主要针对现代中文，此处仅作辅助特征，
最终判定由 LLM 完成。
"""
import logging
from collections import Counter
from typing import Any

try:
    from snownlp import SnowNLP
    HAS_SNOWNLP = True
except ImportError:
    HAS_SNOWNLP = False
    logging.warning("SnowNLP 未安装，情感分析将返回默认值")

logger = logging.getLogger(__name__)


def analyze_poem_sentiment(poem_text: str) -> dict[str, float]:
    """
    分析单首诗词的情感，返回情感指标字典
    sentiment: 0-1（0=极负面，1=极正面）
    """
    if not HAS_SNOWNLP or not poem_text.strip():
        return {"sentiment": 0.5, "label": "neutral"}

    try:
        s = SnowNLP(poem_text)
        score = s.sentiments
        label = "positive" if score > 0.6 else ("negative" if score < 0.4 else "neutral")
        return {"sentiment": round(score, 4), "label": label}
    except Exception as e:
        logger.debug(f"情感分析失败: {e}")
        return {"sentiment": 0.5, "label": "neutral"}


def analyze_poet_sentiment(poems: list[dict]) -> dict[str, Any]:
    """
    批量分析诗人全部作品的情感分布
    返回：
      - avg_sentiment: 平均情感值
      - sentiment_distribution: {positive, negative, neutral} 各占比
      - emotional_volatility: 情感波动性（标准差）
      - darkest_poems: 最悲观的 3 首诗标题
      - brightest_poems: 最乐观的 3 首诗标题
    """
    if not poems:
        return {}

    results = []
    for poem in poems:
        content = poem.get("content", "")
        if not content:
            continue
        sentiment_data = analyze_poem_sentiment(content)
        results.append({
            "title": poem.get("title", ""),
            "sentiment": sentiment_data["sentiment"],
            "label": sentiment_data["label"],
        })

    if not results:
        return {}

    scores = [r["sentiment"] for r in results]
    avg = sum(scores) / len(scores)
    labels = [r["label"] for r in results]
    dist = Counter(labels)
    total = len(labels)

    # 情感波动性（标准差）
    variance = sum((s - avg) ** 2 for s in scores) / len(scores)
    std_dev = variance ** 0.5

    # 极值诗词
    sorted_by_sentiment = sorted(results, key=lambda x: x["sentiment"])
    darkest = [r["title"] for r in sorted_by_sentiment[:3]]
    brightest = [r["title"] for r in sorted_by_sentiment[-3:]]

    return {
        "poem_count_analyzed": len(results),
        "avg_sentiment": round(avg, 4),
        "sentiment_distribution": {
            "positive": round(dist.get("positive", 0) / total, 4),
            "neutral": round(dist.get("neutral", 0) / total, 4),
            "negative": round(dist.get("negative", 0) / total, 4),
        },
        "emotional_volatility": round(std_dev, 4),
        "darkest_poems": darkest,
        "brightest_poems": brightest,
    }
