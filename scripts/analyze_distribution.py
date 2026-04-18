import json
import logging
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import RESULTS_DIR

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def generate_distribution():
    json_files = list(RESULTS_DIR.glob("*_profile.json"))
    mbti_counts = Counter()
    dynasty_counts = Counter()
    
    total_poets = 0
    for file_path in json_files:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            
            mbti_type = data.get("mbti", {}).get("type", "UNKNOWN")
            dynasty = data.get("dynasty", "未知")
            
            # 简单清洗朝代字段（有些 dynasty 可能包含长文本）
            if len(dynasty) > 10:
                # 若太长则取前两个字或按特殊规则清洗，这里简单截断
                dynasty = dynasty[:2]
                
            mbti_counts[mbti_type] += 1
            dynasty_counts[dynasty] += 1
            total_poets += 1
        except Exception as e:
            logger.error(f"Error parsing {file_path.name}: {e}")

    report = {
        "metadata": {
            "total_poets_analyzed": total_poets
        },
        "mbti_distribution": dict(mbti_counts.most_common()),
        "dynasty_distribution": dict(dynasty_counts.most_common())
    }

    output_path = RESULTS_DIR / "mbti_distribution.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        
    logger.info(f"✅ 成功生成分布报告，覆盖 {total_poets} 位诗人，路径: {output_path}")
    logger.info(f"MBTI 分布: {dict(mbti_counts.most_common())}")

if __name__ == "__main__":
    generate_distribution()
