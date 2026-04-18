import json
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def run_export():
    profile_dir = Path("data/results")
    frontend_db_path = profile_dir / "frontend_poets_db.json"
    
    frontend_data = []
    
    # Iterate through all generated profiles
    for file_path in profile_dir.glob("*_profile.json"):
        with open(file_path, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except Exception as e:
                logger.error(f"Failed to parse {file_path.name}: {e}")
                continue
                
        # Extract only what the frontend needs to minimize file size
        try:
            mbti_scores = data.get("mbti", {}).get("scores", {})
            # Frontend uses 1-100 scores for Euclidean distance
            poet_entry = {
                "id": data.get("poet_id", ""),
                "name": data.get("name", ""),
                "mbti_type": data.get("mbti", {}).get("type", ""),
                "scores": {
                    "E_I": mbti_scores.get("E_I", 50),
                    "N_S": mbti_scores.get("N_S", 50),
                    "F_T": mbti_scores.get("F_T", 50),
                    "P_J": mbti_scores.get("P_J", 50),
                },
                "persona": {
                    "title": data.get("persona", {}).get("title", f"神秘词客 · {data.get('name')}"),
                    "description": data.get("persona", {}).get("description", "主打一个随心所欲。"),
                    "signature": data.get("persona", {}).get("signature_poem", ""),
                    "translation": data.get("persona", {}).get("modern_translation", "")
                }
            }
            frontend_data.append(poet_entry)
        except Exception as e:
            logger.error(f"Error packing data from {file_path.name}: {e}")
            
    with open(frontend_db_path, "w", encoding="utf-8") as f:
        # Minified json for frontend
        json.dump(frontend_data, f, ensure_ascii=False, separators=(',', ':'))
        
    logger.info(f"✅ 成功打包 {len(frontend_data)} 位诗人的前端数据库！")
    logger.info(f"保存至: {frontend_db_path}")

if __name__ == "__main__":
    run_export()
