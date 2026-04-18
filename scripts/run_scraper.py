"""
一键数据采集脚本
用法：
  python scripts/run_scraper.py --tier 1          # 只爬 Tier1
  python scripts/run_scraper.py --tier 1 2        # 爬 Tier1 + Tier2
  python scripts/run_scraper.py --names 李白 杜甫  # 只爬指定诗人
  python scripts/run_scraper.py --tier 1 2 3      # 全量爬取
"""
import argparse
import json
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import TIER_CONFIG_PATH, POEM_LIMIT
from scrapers.gushiwen import GushiwenScraper

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger(__name__)


def load_tier_config() -> dict:
    with open(TIER_CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description="诗人数据采集脚本")
    parser.add_argument("--tier", nargs="+", type=int, choices=[1, 2, 3],
                        help="要爬取的 Tier 层（1/2/3）")
    parser.add_argument("--names", nargs="+", type=str,
                        help="指定诗人姓名（优先级高于 --tier）")
    args = parser.parse_args()

    config = load_tier_config()
    scraper = GushiwenScraper()

    if args.names:
        # 按名字查找
        all_poets = config.get("tier1", []) + config.get("tier2", [])
        targets = [p for p in all_poets if p["name"] in args.names]
        not_found = set(args.names) - {p["name"] for p in targets}
        if not_found:
            # 构造临时条目
            for name in not_found:
                targets.append({"id": name, "name": name})
        logger.info(f"指定模式：爬取 {[p['name'] for p in targets]}")
        scraper.scrape_batch(targets, max_poems=9999)

    elif args.tier:
        for tier_num in sorted(args.tier):
            tier_key = f"tier{tier_num}"
            poets = config.get(tier_key, [])
            max_poems = POEM_LIMIT.get(tier_num, 15)
            logger.info(f"\n{'='*40}")
            logger.info(f"开始爬取 Tier{tier_num}（{len(poets)} 位诗人，每位最多 {max_poems} 首）")
            logger.info(f"{'='*40}")
            scraper.scrape_batch(poets, max_poems=max_poems)

    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
