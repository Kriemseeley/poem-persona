"""
古文岛（guwendao.net）爬虫 v3
核心策略：直接用诗人名字构造作品列表 URL，完全绕过搜索页（搜索页有反爬跳转限制）

验证有效的 URL：
  作品列表：https://www.guwendao.net/shiwens/default.aspx?astr={诗人名}&page={n}
  诗人详情：https://www.guwendao.net/authorv_{hash}.aspx（可选，从tier_config中维护）
"""
import json
import logging
import re
import sys
from pathlib import Path
from urllib.parse import urljoin

from tqdm import tqdm

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import RAW_DIR
from scrapers.base import BaseScraper

logger = logging.getLogger(__name__)


class GushiwenScraper(BaseScraper):
    """古文岛爬虫 v3 —— 绕过搜索页反爬限制"""

    BASE_URL = "https://www.guwendao.net"

    def __init__(self):
        super().__init__()
        (RAW_DIR / "poets").mkdir(parents=True, exist_ok=True)
        (RAW_DIR / "poems").mkdir(parents=True, exist_ok=True)

    # ─────────────────────────────────────────────────
    # 1. 搜索诗人详情页（仅在有需要时调用，可能被反爬）
    # ─────────────────────────────────────────────────

    def search_author(self, name: str) -> dict | None:
        """
        尝试搜索诗人的 authorv_ 详情链接
        注意：搜索页有频率限制，失败时返回 None（不影响作品采集）
        """
        self.session.headers["Referer"] = f"{self.BASE_URL}/"
        soup = self.get_soup(
            f"{self.BASE_URL}/search.aspx", params={"value": name}
        )
        if soup is None:
            return None

        # 检测反爬跳转
        if "login.aspx" in str(soup) or "user/login" in str(soup):
            logger.warning(f"搜索页被重定向到登录（反爬），跳过：{name}")
            return None

        link = soup.select_one("a[href*='authorv_']")
        if not link:
            return None

        href = link.get("href", "")
        author_url = urljoin(self.BASE_URL, href)
        bio = ""
        parent = link.find_parent("div")
        if parent:
            for p in parent.select("p"):
                text = p.get_text(strip=True)
                if text and len(text) > 15:
                    bio = text
                    break

        logger.info(f"找到诗人：{name} -> {author_url}")
        return {"name": name, "url": author_url, "biography_short": bio}

    # ─────────────────────────────────────────────────
    # 2. 爬取诗人详情页（需要 author_url）
    # ─────────────────────────────────────────────────

    def scrape_author_detail(self, author_url: str) -> dict:
        """爬取诗人详情页生平信息"""
        soup = self.get_soup(author_url)
        if soup is None:
            return {}

        result = {"url": author_url, "name": "", "dynasty": "",
                  "biography_short": "", "biography_full": ""}

        h1 = soup.select_one("h1")
        if h1:
            result["name"] = h1.get_text(strip=True)

        short_paras = []
        for p in soup.select("div.sonspic div.cont p, div.cont p"):
            text = p.get_text(strip=True)
            if text and text != result["name"]:
                short_paras.append(text)
        result["biography_short"] = "\n".join(short_paras[:3])

        for text in short_paras:
            if any(kw in text for kw in ["朝", "代", "年", "生于", "字"]):
                result["dynasty"] = text[:80]
                break

        full_div = soup.select_one("div.contyishang")
        result["biography_full"] = (
            full_div.get_text(separator="\n", strip=True) if full_div
            else result["biography_short"]
        )
        return result

    # ─────────────────────────────────────────────────
    # 3. 直接用诗人名爬取作品列表（核心，不依赖搜索）
    # ─────────────────────────────────────────────────

    def scrape_author_poems(self, name: str, max_poems: int = 9999) -> list[dict]:
        """
        直接构造作品列表 URL，无需搜索
        URL: /shiwens/default.aspx?astr={name}&page={n}
        """
        poems = []
        page = 1
        list_url = f"{self.BASE_URL}/shiwens/default.aspx"
        self.session.headers["Referer"] = f"{self.BASE_URL}/"
        import time

        while len(poems) < max_poems:
            params = {"astr": name, "page": page}
            soup = self.get_soup(list_url, params=params)
            if soup is None:
                break

            # 检测反爬
            if "login.aspx" in str(soup):
                logger.warning(f"第{page}页被反爬，等待10s重试")
                time.sleep(10)
                soup = self.get_soup(list_url, params=params)
                if soup is None or "login.aspx" in str(soup):
                    break

            sons = soup.select("div.sons")
            if not sons:
                logger.debug(f"第 {page} 页无诗词内容，停止")
                break

            page_count = 0
            for son in sons:
                if len(poems) >= max_poems:
                    break
                title_tag = (
                    son.select_one(".cont p a b") or
                    son.select_one(".cont p a") or
                    son.select_one("p a b") or
                    son.select_one("p a")
                )
                content_div = (
                    son.select_one(".cont div.contson") or
                    son.select_one("div.contson")
                )
                if not content_div:
                    continue

                title = title_tag.get_text(strip=True) if title_tag else "无题"
                content = content_div.get_text(separator="\n", strip=True)
                content = re.sub(
                    r"(译文|注释|赏析|拼音版|简析|背景|创作背景)[\s\S]*",
                    "", content
                ).strip()

                if content and len(content) > 5:
                    poems.append({
                        "title": title,
                        "content": content,
                        "source_page": page,
                    })
                    page_count += 1

            logger.debug(f"第{page}页：{page_count}首，累计{len(poems)}首")

            if page_count == 0:
                break

            has_next = (
                soup.select_one(f"a[href*='page={page + 1}']") or
                soup.find("a", string=re.compile(r"下一页|›|»"))
            )
            if not has_next:
                break
            page += 1

        logger.info(f"共采集 {len(poems)} 首作品（{name}）")
        return poems

    # ─────────────────────────────────────────────────
    # 4. 完整爬取单个诗人
    # ─────────────────────────────────────────────────

    def scrape_poet(self, poet_id: str, name: str, max_poems: int = 9999,
                    author_url: str = None) -> bool:
        """
        爬取单个诗人，支持断点续传
        author_url: 可选，若提供则直接爬取生平详情（跳过搜索）
        """
        poet_file = RAW_DIR / "poets" / f"{poet_id}.json"
        poems_file = RAW_DIR / "poems" / f"{poet_id}_poems.json"

        if poet_file.exists() and poems_file.exists():
            logger.info(f"[跳过] {name} 已存在")
            return True

        logger.info(f"[开始] {name}")

        # 生平详情（尽力而为，失败不影响作品采集）
        detail = {}
        if author_url:
            detail = self.scrape_author_detail(author_url)
        else:
            found = self.search_author(name)
            if found and found.get("url"):
                detail = self.scrape_author_detail(found["url"])

        poet_data = {
            "poet_id": poet_id,
            "name": name,
            "url": author_url or detail.get("url", ""),
            **detail,
        }

        # 作品采集（核心，直接构造 URL）
        poems = self.scrape_author_poems(name, max_poems=max_poems)

        if not poems:
            logger.error(f"[失败] {name}：未采集到任何作品")
            return False

        with open(poet_file, "w", encoding="utf-8") as f:
            json.dump(poet_data, f, ensure_ascii=False, indent=2)
        with open(poems_file, "w", encoding="utf-8") as f:
            json.dump(
                {"poet_id": poet_id, "name": name, "poems": poems},
                f, ensure_ascii=False, indent=2
            )

        logger.info(f"[完成] {name}：{len(poems)} 首")
        return True

    # ─────────────────────────────────────────────────
    # 5. 批量爬取
    # ─────────────────────────────────────────────────

    def scrape_batch(self, poets: list[dict], max_poems: int = 9999):
        """批量爬取，poet 字段可含 author_url（可选）"""
        success, failed = [], []
        for poet in tqdm(poets, desc="爬取进度"):
            ok = self.scrape_poet(
                poet_id=poet["id"],
                name=poet["name"],
                max_poems=max_poems,
                author_url=poet.get("author_url"),
            )
            (success if ok else failed).append(poet["name"])

        logger.info(f"成功：{len(success)} 位 | 失败：{len(failed)} 位")
        if failed:
            logger.warning(f"失败：{failed}")
        return success, failed
