import csv
import json
import logging
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import RESULTS_DIR

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def export_to_csv():
    output_file = RESULTS_DIR / "all_poets_mbti.csv"
    
    # 获取所有的结果 json 文件
    json_files = list(RESULTS_DIR.glob("*_profile.json"))
    if not json_files:
        logger.warning(f"在 {RESULTS_DIR} 中没有找到任何 _profile.json 文件。")
        return

    # 定义 CSV 表头
    headers = [
        "poet_id", "name", "dynasty", "tier", 
        "mbti_type", "E_I", "N_S", "F_T", "P_J", 
        "persona_title", "signature_poem"
    ]

    count = 0
    all_rows = []
    
    for file_path in json_files:
        try:
            with open(file_path, "r", encoding="utf-8") as jf:
                data = json.load(jf)
            
            mbti = data.get("mbti", {})
            scores = mbti.get("scores", {})
            persona = data.get("persona", {})
            
            mbti_type = mbti.get("type", "UNKNOWN")
            row = [
                data.get("poet_id", ""),
                data.get("name", ""),
                data.get("dynasty", ""),
                data.get("tier", ""),
                mbti_type,
                scores.get("E_I", ""),
                scores.get("N_S", ""),
                scores.get("F_T", ""),
                scores.get("P_J", ""),
                persona.get("title", ""),
                persona.get("signature_poem", "")
            ]
            all_rows.append((mbti_type, row))
            count += 1
        except Exception as e:
            logger.error(f"处理文件 {file_path.name} 时出错: {e}")
            
    # 按 MBTI 类型排序（例如所有的 INFP 会排在一起）
    all_rows.sort(key=lambda x: x[0])
    
    with open(output_file, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for _, row in all_rows:
            writer.writerow(row)
            
    logger.info(f"✅ 成功导出并按分类排序了 {count} 位诗人的分析结果至 {output_file.name}")

if __name__ == "__main__":
    export_to_csv()
