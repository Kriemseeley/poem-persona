"""
数据采集与分析一体化编排脚本
用法：
  python scripts/run_analysis.py --stage all --tier 1       # 执行所有阶段（爬虫->NLP->MBTI）
  python scripts/run_analysis.py --stage nlp --tier 1 2     # 只执行 NLP 阶段
  python scripts/run_analysis.py --stage mbti --tier 1      # 只执行 MBTI 阶段
  python scripts/run_analysis.py --stage all --names 李白   # 针对特定诗人
"""
import argparse
import sys
import logging
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import TIER_CONFIG_PATH, POEM_LIMIT
from scrapers.gushiwen import GushiwenScraper
from nlp.feature_pipeline import run_pipeline_batch
from analyzer.mbti import MBTIAnalyzer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger(__name__)


def load_tier_config() -> dict:
    with open(TIER_CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def get_target_poets(args, config: dict) -> list[dict]:
    """根据参数获取需要处理的诗人列表"""
    targets = []
    if args.names:
        all_poets = config.get("tier1", []) + config.get("tier2", []) + config.get("tier3", [])
        for name in args.names:
            found = next((p for p in all_poets if p["name"] == name), None)
            if found:
                targets.append(found)
            else:
                targets.append({"id": name, "name": name, "tier": 3})
    elif args.tier:
        for t in args.tier:
            tier_list = config.get(f"tier{t}", [])
            for p in tier_list:
                p["tier"] = t  # 补充 tier 信息
            targets.extend(tier_list)
    return targets


def main():
    parser = argparse.ArgumentParser(description="诗词数据采集与分析统筹管线")
    parser.add_argument("--stage", type=str, required=True,
                        choices=["scrape", "nlp", "mbti", "all"],
                        help="运行阶段：scrape(爬虫), nlp(特征提取), mbti(大模型判定), all(全流程)")
    parser.add_argument("--tier", nargs="+", type=int, choices=[1, 2, 3],
                        help="要处理的 Tier 层级")
    parser.add_argument("--names", nargs="+", type=str,
                        help="指定诗人姓名（测试用）")
    parser.add_argument("--force", action="store_true",
                        help="是否强制重新计算（跳过缓存）")
    
    args = parser.parse_args()

    if not args.tier and not args.names:
        logger.error("必须指定 --tier 或 --names 参数！")
        sys.exit(1)

    config = load_tier_config()
    targets = get_target_poets(args, config)
    
    if not targets:
        logger.warning("没有找到需要处理的诗人目标！")
        return

    logger.info(f"======== 分析任务启动 ========")
    logger.info(f"目标数量：{len(targets)} 位诗人")
    logger.info(f"执行阶段：{args.stage.upper()}")

    # 1. 爬虫阶段
    if args.stage in ["scrape", "all"]:
        logger.info("\n>>> [1/3] 开始采集数据 (Scraper)")
        scraper = GushiwenScraper()
        
        # 为了兼容不同的层级使用不同的 limit，这里直接对每个人遍历，或者简单按参数处理
        # 简单起见，如果指定了多个 tier，就一起跑
        for t in targets:
            tier = t.get("tier", 3)
            # 因为 settings.py 中 POEM_LIMIT 都设置为 100，这里直接取
            limit = POEM_LIMIT.get(tier, 100)
            scraper.scrape_poet(t["id"], t["name"], max_poems=limit, author_url=t.get("author_url"))

    poet_ids = [t["id"] for t in targets]

    # 2. NLP 特征提取阶段
    if args.stage in ["nlp", "all"]:
        logger.info("\n>>> [2/3] 开始提取 NLP 特征")
        run_pipeline_batch(poet_ids, force=args.force)

    # 3. MBTI 大模型分析阶段
    if args.stage in ["mbti", "all"]:
        logger.info("\n>>> [3/3] 开始调用 LLM 进行 MBTI 判定")
        # 如果是混合 tier，就默认按照 tier1 的模型配置吧
        primary_tier = args.tier[0] if args.tier else 1
        analyzer = MBTIAnalyzer(tier=primary_tier)
        analyzer.analyze_batch(poet_ids, force=args.force)

    logger.info("\n======== 任务执行完毕 ========")

if __name__ == "__main__":
    main()
