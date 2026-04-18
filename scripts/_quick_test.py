"""
快速验证爬虫：每人采集最多 30 首诗，验证流程跑通
"""
import sys
import logging
sys.path.insert(0, '.')

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)

from scrapers.gushiwen import GushiwenScraper

scraper = GushiwenScraper()

test_poets = [
    {"id": "libai", "name": "李白"},
    {"id": "dufu", "name": "杜甫"},
    {"id": "sushi", "name": "苏轼"},
]

success, failed = scraper.scrape_batch(test_poets, max_poems=30)
print(f"\n最终结果：成功={success}, 失败={failed}")

# 打印第一个成功的文件内容摘要
import json
from pathlib import Path
for pid in ["libai", "dufu", "sushi"]:
    pf = Path(f"data/raw/poets/{pid}.json")
    pm = Path(f"data/raw/poems/{pid}_poems.json")
    if pf.exists() and pm.exists():
        with open(pf, encoding="utf-8") as f:
            p = json.load(f)
        with open(pm, encoding="utf-8") as f:
            poems = json.load(f)
        print(f"\n{p['name']}：URL={p.get('url','')}")
        print(f"  简介前50字：{p.get('biography_short','')[:50]}")
        print(f"  诗词数量：{len(poems.get('poems',[]))}")
        if poems.get('poems'):
            print(f"  第一首：{poems['poems'][0]['title']} | {poems['poems'][0]['content'][:30]}")
