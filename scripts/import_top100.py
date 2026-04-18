import json
import logging
import re
from pathlib import Path
from collections import defaultdict
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import TIER_CONFIG_PATH, RAW_DIR

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

def load_existing_poets():
    with open(TIER_CONFIG_PATH, "r", encoding="utf-8") as f:
        config = json.load(f)
    existing_names = set()
    for tier in ['tier1', 'tier2', 'tier3']:
        for p in config.get(tier, []):
            existing_names.add(p['name'])
    return existing_names, config

def clean_text(text):
    return re.sub(r'\s+', '', str(text)) if text else ""

def generate_id(name):
    # 为简单起见，使用名字拼音首字母或直接使用名字，为了避免拼音冲突，直接用拼音库或直接用名字作为id
    # 这里我们引入 pypinyin 如果有的话，否则就用名字本身作为 fallback
    try:
        from pypinyin import lazy_pinyin
        return "".join(lazy_pinyin(name))
    except ImportError:
        return name

def run_import():
    base_dir = Path("data/chinese-poetry")
    if not base_dir.exists():
        logger.error("请先克隆 chinese-poetry 到 data/chinese-poetry")
        return
        
    existing_names, config = load_existing_poets()
    logger.info(f"已存在的诗人数量: {len(existing_names)}")
    
    authors_info = {}
    
    # 1. 加载作者生平
    author_files = [
        ("唐", base_dir / "全唐诗" / "authors.tang.json"),
        ("宋", base_dir / "全唐诗" / "authors.song.json"),
        ("宋词", base_dir / "宋词" / "author.song.json")
    ]
    
    for dynasty, path in author_files:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
                for item in data:
                    name = item.get("name", "").strip()
                    desc = clean_text(item.get("desc", ""))
                    short_desc = clean_text(item.get("description", ""))
                    final_desc = desc if len(desc) > len(short_desc) else short_desc
                    if name and final_desc:
                        # 宋词目录下的作者描述很多是 description
                        if dynasty == "宋词":
                            authors_info[name] = {"dynasty": "宋", "desc": final_desc}
                        else:
                            authors_info[name] = {"dynasty": dynasty, "desc": final_desc}
                            
    # 2. 统计作品数量并收集作品
    author_poems_count = defaultdict(int)
    author_poems_list = defaultdict(list)
    
    poem_files = list((base_dir / "全唐诗").glob("poet.tang.*.json")) + \
                 list((base_dir / "全唐诗").glob("poet.song.*.json")) + \
                 list((base_dir / "宋词").glob("ci.song.*.json"))
                 
    for file_path in poem_files:
        with open(file_path, "r", encoding="utf-8") as f:
            poems = json.load(f)
            for poem in poems:
                author = poem.get("author", "").strip()
                if not author:
                    continue
                # 只收集有生平的作者（大模型需要）且不在我们 existing_names 中的
                if author in authors_info and author not in existing_names:
                    title = poem.get("title", poem.get("rhythmic", ""))
                    paragraphs = poem.get("paragraphs", [])
                    content = "\n".join(paragraphs)
                    if title and content:
                        author_poems_count[author] += 1
                        # 最多保留100首
                        if len(author_poems_list[author]) < 100:
                            author_poems_list[author].append({
                                "title": title,
                                "content": content
                            })
                            
    # 3. 排序取出 Top 100
    sorted_authors = sorted(author_poems_count.items(), key=lambda x: x[1], reverse=True)
    top_100_names = [x[0] for x in sorted_authors[:100]]
    
    logger.info("Top 100 作品最多的漏网著名诗人：")
    for name in top_100_names:
        logger.info(f"{name}: {author_poems_count[name]} 首")
        
    # 4. 生成数据
    if "tier3" not in config:
        config["tier3"] = []
        
    poets_dir = RAW_DIR / "poets"
    poems_dir = RAW_DIR / "poems"
    poets_dir.mkdir(parents=True, exist_ok=True)
    poems_dir.mkdir(parents=True, exist_ok=True)
    
    added_to_tier3 = []
    
    for name in top_100_names:
        pid = generate_id(name)
        info = authors_info[name]
        
        # 写入诗人配置
        poet_data = {
            "id": pid,
            "name": name,
            "dynasty": info["dynasty"],
            "biography_short": info["desc"][:200],
            "biography_full": info["desc"]
        }
        with open(poets_dir / f"{pid}.json", "w", encoding="utf-8") as f:
            json.dump(poet_data, f, ensure_ascii=False, indent=2)
            
        # 写入作品配置
        poem_data = {
            "poet_id": pid,
            "name": name,
            "poems": author_poems_list[name]
        }
        with open(poems_dir / f"{pid}_poems.json", "w", encoding="utf-8") as f:
            json.dump(poem_data, f, ensure_ascii=False, indent=2)
            
        # 加入 tier3 列表
        config["tier3"].append({
            "id": pid,
            "name": name,
            "dynasty": info["dynasty"],
            "note": f"作品数量 Top100补充 ({author_poems_count[name]}首)"
        })
        added_to_tier3.append(name)
        
    with open(TIER_CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
        
    logger.info(f"✅ 成功导入 {len(top_100_names)} 位极具影响力的诗人！")
    logger.info("现在您可以运行 `python scripts/run_analysis.py --stage all --tier 3` 来处理他们。")

if __name__ == "__main__":
    run_import()
