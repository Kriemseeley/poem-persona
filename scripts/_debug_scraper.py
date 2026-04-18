"""临时调试脚本：测试古文岛各 URL 是否能被 requests 访问"""
import sys
sys.path.insert(0, '.')
from scrapers.base import BaseScraper

s = BaseScraper()

# 测试1：作品列表页
print("=== 测试1：作品列表页 ===")
s.session.headers.update({
    "Referer": "https://www.guwendao.net/",
    "Cookie": "",
})
soup = s.get_soup("https://www.guwendao.net/shiwens/default.aspx", params={"astr": "李白"})
if soup:
    sons = soup.select("div.sons")
    print(f"div.sons 数量: {len(sons)}")
    if sons:
        first = sons[0]
        title_tag = (
            first.select_one(".cont p a b") or
            first.select_one(".cont p a") or
            first.select_one("p a")
        )
        content_div = first.select_one("div.contson")
        print(f"第一首标题: {title_tag.get_text(strip=True) if title_tag else '未找到'}")
        print(f"正文前50字: {content_div.get_text()[:50] if content_div else '未找到'}")
    else:
        # 看HTML的一部分找真实结构
        print("HTML前2000字符（找div结构）:")
        html = str(soup)
        # 找含class的div
        import re
        divs = re.findall(r'<div[^>]*class="([^"]*)"', html)
        print("所有div class:", list(set(divs))[:30])
        print("\nHTML片段:")
        print(html[2000:4000])
else:
    print("请求失败")

print()
print("=== 测试2：搜索页加Referer ===")
s.session.headers["Referer"] = "https://www.guwendao.net/"
soup2 = s.get_soup("https://www.guwendao.net/search.aspx", params={"value": "李白"})
if soup2:
    import re
    html2 = str(soup2)
    divs2 = re.findall(r'<div[^>]*class="([^"]*)"', html2)
    print("所有div class:", list(set(divs2))[:20])
    cards = soup2.select("div.sonspic")
    links = soup2.select('a[href*="authorv_"]')
    print(f"sonspic: {len(cards)}, authorv_链接: {len(links)}")
    if links:
        for lk in links[:3]:
            print(f"  {lk.get('href')} | {lk.get_text(strip=True)[:20]}")
    else:
        print("搜索页HTML前1000字:")
        print(html2[1000:2000])
else:
    print("请求失败")
