"""调试杜甫/苏轼为什么搜索失败"""
import sys
sys.path.insert(0, '.')
import logging
logging.basicConfig(level=logging.DEBUG, format="%(message)s")
from scrapers.base import BaseScraper

s = BaseScraper()
s.session.headers["Referer"] = "https://www.guwendao.net/"

for name in ["杜甫", "苏轼"]:
    print(f"\n=== 搜索：{name} ===")
    soup = s.get_soup("https://www.guwendao.net/search.aspx", params={"value": name})
    if soup is None:
        print("请求失败")
        continue

    # 找所有 a 标签的 href
    import re
    all_a = soup.select("a")
    author_links = [a for a in all_a if "authorv_" in str(a.get("href", ""))]
    print(f"authorv_ 链接数: {len(author_links)}")
    for lk in author_links[:5]:
        print(f"  href={lk.get('href')} text={lk.get_text(strip=True)[:20]}")

    # 找所有 div class
    divs = set(str(d.get("class", "")) for d in soup.select("div") if d.get("class"))
    print(f"div classes: {list(divs)[:15]}")

    # 输出部分 HTML
    html_text = str(soup)
    # 找 authorv 位置
    idx = html_text.find("authorv_")
    if idx > 0:
        print(f"authorv_ 出现位置：{idx}")
        print(f"上下文：{html_text[max(0,idx-50):idx+100]}")
    else:
        print("HTML 中无 authorv_ 字样")
        print("HTML 前500字符：")
        print(html_text[:500])
