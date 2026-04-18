"""
数据完整性校验脚本
检查已爬取的数据质量：
  - 文件是否存在
  - 诗词数量是否达标
  - 生平简介是否为空
  - JSON 格式是否正常
用法：python scripts/validate_data.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import RAW_DIR, TIER_CONFIG_PATH, POEM_LIMIT


def validate():
    with open(TIER_CONFIG_PATH, encoding="utf-8") as f:
        config = json.load(f)

    report = {
        "total": 0,
        "ok": [],
        "missing_poet_file": [],
        "missing_poems_file": [],
        "empty_biography": [],
        "low_poem_count": [],
        "json_error": [],
    }

    for tier_num in [1, 2]:
        tier_key = f"tier{tier_num}"
        poets = config.get(tier_key, [])
        min_poems = max(5, POEM_LIMIT.get(tier_num, 15) // 5)

        for poet in poets:
            pid = poet["id"]
            name = poet["name"]
            report["total"] += 1

            poet_file = RAW_DIR / "poets" / f"{pid}.json"
            poems_file = RAW_DIR / "poems" / f"{pid}_poems.json"

            # 检查文件是否存在
            if not poet_file.exists():
                report["missing_poet_file"].append(name)
                continue
            if not poems_file.exists():
                report["missing_poems_file"].append(name)
                continue

            # 检查 JSON 格式
            try:
                with open(poet_file, encoding="utf-8") as f:
                    poet_data = json.load(f)
                with open(poems_file, encoding="utf-8") as f:
                    poems_data = json.load(f)
            except json.JSONDecodeError:
                report["json_error"].append(name)
                continue

            # 检查生平
            bio = poet_data.get("biography_short", "") or poet_data.get("biography_full", "")
            if not bio or len(bio) < 20:
                report["empty_biography"].append(name)

            # 检查诗词数量
            poem_count = len(poems_data.get("poems", []))
            if poem_count < min_poems:
                report["low_poem_count"].append(
                    f"{name}（{poem_count} 首，期望 ≥ {min_poems}）"
                )
            else:
                report["ok"].append(f"{name}（{poem_count} 首）")

    # 打印报告
    print("\n" + "=" * 50)
    print("📊 数据验证报告")
    print("=" * 50)
    print(f"  总计: {report['total']} 位 | ✅ 正常: {len(report['ok'])} 位")
    print()

    issues = [
        ("❌ 缺少诗人信息文件", report["missing_poet_file"]),
        ("❌ 缺少诗词文件", report["missing_poems_file"]),
        ("⚠️  JSON 格式错误", report["json_error"]),
        ("⚠️  生平简介为空或极短", report["empty_biography"]),
        ("⚠️  诗词数量不足", report["low_poem_count"]),
    ]

    has_issue = False
    for label, items in issues:
        if items:
            has_issue = True
            print(f"{label}（{len(items)} 位）：")
            for item in items:
                print(f"    - {item}")
            print()

    if not has_issue:
        print("🎉 全部数据验证通过！")

    print("=" * 50)
    return report


if __name__ == "__main__":
    validate()
