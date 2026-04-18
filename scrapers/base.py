"""
爬虫基类
封装通用的请求逻辑：随机 UA、重试、延迟、异常处理
"""
import time
import random
import logging
from pathlib import Path
import requests
from bs4 import BeautifulSoup
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import (
    USER_AGENTS, MAX_RETRIES, REQUEST_TIMEOUT,
    SCRAPE_DELAY_MIN, SCRAPE_DELAY_MAX, GUSHIWEN_COOKIE
)

logger = logging.getLogger(__name__)


class BaseScraper:
    """所有爬虫的基类，提供通用的请求和解析工具"""

    def __init__(self, log_level=logging.INFO):
        logging.basicConfig(
            level=log_level,
            format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%H:%M:%S"
        )
        self.session = requests.Session()
        self._update_headers()

    def _update_headers(self):
        """随机轮换 User-Agent，并注入 Cookie（如果存在）"""
        headers = {
            "User-Agent": random.choice(USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Accept-Encoding": "gzip, deflate, br",
            "Connection": "keep-alive",
        }
        if GUSHIWEN_COOKIE:
            headers["Cookie"] = GUSHIWEN_COOKIE
            
        self.session.headers.update(headers)

    def _sleep(self):
        """随机延迟，避免被反爬"""
        delay = random.uniform(SCRAPE_DELAY_MIN, SCRAPE_DELAY_MAX)
        logger.debug(f"延迟 {delay:.1f}s")
        time.sleep(delay)

    def get(self, url: str, params: dict = None) -> requests.Response | None:
        """
        带重试的 GET 请求
        返回 Response 对象，失败时返回 None
        """
        self._update_headers()
        for attempt in range(1, MAX_RETRIES + 1):
            try:
                resp = self.session.get(
                    url, params=params, timeout=REQUEST_TIMEOUT
                )
                resp.raise_for_status()
                logger.debug(f"GET {url} → {resp.status_code}")
                self._sleep()
                return resp
            except requests.HTTPError as e:
                logger.warning(f"HTTP错误 (尝试 {attempt}/{MAX_RETRIES}): {e}")
                if attempt == MAX_RETRIES:
                    return None
                time.sleep(attempt * 3)
            except requests.RequestException as e:
                logger.warning(f"请求失败 (尝试 {attempt}/{MAX_RETRIES}): {e}")
                if attempt == MAX_RETRIES:
                    return None
                time.sleep(attempt * 3)
        return None

    def parse_html(self, html: str | bytes) -> BeautifulSoup:
        """将 HTML 解析为 BeautifulSoup 对象"""
        return BeautifulSoup(html, "lxml")

    def get_soup(self, url: str, params: dict = None) -> BeautifulSoup | None:
        """GET 请求并直接返回 BeautifulSoup 对象"""
        resp = self.get(url, params=params)
        if resp is None:
            return None
        return self.parse_html(resp.content)
