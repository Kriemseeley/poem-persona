"""
MBTI 分析管线
负责将生平数据和 NLP 特征整合后送入 LLM 进行分析
"""
import json
import logging
from pathlib import Path
from tqdm import tqdm
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import RAW_DIR, FEATURES_DIR, RESULTS_DIR
from analyzer.llm_client import LLMClient
from analyzer.prompts.mbti_prompt import SYSTEM_PROMPT, generate_user_prompt

logger = logging.getLogger(__name__)

class MBTIAnalyzer:
    def __init__(self, tier: int = 1):
        self.tier = tier
        self.client = LLMClient(tier=tier)
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    def load_poet_data(self, poet_id: str) -> dict:
        """加载诗人的生平和 NLP 特征"""
        poet_file = RAW_DIR / "poets" / f"{poet_id}.json"
        features_file = FEATURES_DIR / f"{poet_id}_features.json"

        if not poet_file.exists():
            logger.warning(f"缺少生平数据：{poet_id}")
            return {}
        if not features_file.exists():
            logger.warning(f"缺少 NLP 特征数据（请先运行 nlp 阶段）：{poet_id}")
            return {}

        with open(poet_file, encoding="utf-8") as f:
            poet_data = json.load(f)
        with open(features_file, encoding="utf-8") as f:
            features_data = json.load(f)

        return {
            "name": poet_data.get("name", poet_id),
            "dynasty": poet_data.get("dynasty", ""),
            "biography": poet_data.get("biography_full", poet_data.get("biography_short", "")),
            "nlp_features": features_data
        }

    def analyze_poet(self, poet_id: str, force: bool = False) -> dict | None:
        """调用 LLM 进行 MBTI 判定"""
        output_file = RESULTS_DIR / f"{poet_id}_profile.json"

        if output_file.exists() and not force:
            logger.info(f"[跳过] {poet_id} MBTI 分析结果已存在")
            with open(output_file, encoding="utf-8") as f:
                return json.load(f)

        data = self.load_poet_data(poet_id)
        if not data:
            return None

        # 截断生平，防止 token 超出（可选操作，大模型通常支持很长的 context）
        bio = data["biography"][:1500] + ("..." if len(data["biography"]) > 1500 else "")

        user_prompt = generate_user_prompt(
            poet_name=data["name"],
            biography=bio,
            nlp_features=data["nlp_features"]
        )

        logger.info(f"正在向 LLM 请求 MBTI 分析：{data['name']} ...")
        result = self.client.chat_json(
            system_prompt=SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=0.4, # 适当的温度保证创造性（文案梗）与稳定性（分类）的平衡
            max_tokens=1024
        )

        if "error" in result:
            logger.error(f"[失败] LLM 解析失败：{poet_id}")
            return None

        # 整理最终的输出结构
        final_profile = {
            "poet_id": poet_id,
            "name": data["name"],
            "dynasty": data["dynasty"],
            "tier": self.tier,
            "mbti": {
                "type": result.get("type", "UNKNOWN"),
                "scores": result.get("scores", {}),
                "confidence": result.get("confidence", "low"),
                "explanation": result.get("explanation", "")
            },
            "persona": result.get("persona", {}),
            "nlp_summary": data["nlp_features"].get("mbti_raw_indicators", {})
        }

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(final_profile, f, ensure_ascii=False, indent=2)

        logger.info(f"[完成] MBTI 分析完毕：{data['name']} -> {result.get('type')}")
        return final_profile

    def analyze_batch(self, poet_ids: list[str], force: bool = False):
        """批量分析"""
        success, failed = [], []
        for pid in tqdm(poet_ids, desc="LLM MBTI 分析"):
            res = self.analyze_poet(pid, force=force)
            if res:
                success.append(pid)
            else:
                failed.append(pid)
        
        logger.info(f"\n✅ 成功：{len(success)} | ❌ 失败：{len(failed)}")
        return success, failed
