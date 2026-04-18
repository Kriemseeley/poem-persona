"""
全局配置文件
从 .env 文件或环境变量读取敏感信息
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 加载 .env 文件
load_dotenv()

# ── 项目根路径 ──────────────────────────────────────────
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
FEATURES_DIR = DATA_DIR / "features"
RESULTS_DIR = DATA_DIR / "results"

# ── LLM API ────────────────────────────────────────────
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# DeepSeek（国内中文语境首选）
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")
DEEPSEEK_BASE_URL = "https://api.deepseek.com"

# 阿里云 Qwen（备用）
QWEN_API_KEY = os.getenv("QWEN_API_KEY", "")
QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"

# 默认使用 DeepSeek（中文语境最优）
# 可选值：deepseek | qwen | claude | openai
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "deepseek")

# 各 Provider 的模型配置
LLM_MODELS = {
    "deepseek": {
        "tier1": "deepseek-chat",      # DeepSeek-V3，Tier1 深度分析
        "tier2": "deepseek-chat",      # 同模型，控制成本
        "tier3": "deepseek-chat",
    },
    "qwen": {
        "tier1": "qwen-max",           # 通义千问 Max
        "tier2": "qwen-plus",          # 通义千问 Plus
        "tier3": "qwen-turbo",         # 通义千问 Turbo（最便宜）
    },
    "claude": {
        "tier1": "claude-opus-4-5",
        "tier2": "claude-haiku-3-5",
        "tier3": "claude-haiku-3-5",
    },
    "openai": {
        "tier1": "gpt-4o",
        "tier2": "gpt-4o-mini",
        "tier3": "gpt-4o-mini",
    },
}

# ── 爬虫配置 ────────────────────────────────────────────
SCRAPE_DELAY_MIN = 2.0   # 请求最小间隔（秒）
SCRAPE_DELAY_MAX = 5.0   # 请求最大间隔（秒）
MAX_RETRIES = 3
REQUEST_TIMEOUT = 15

# 反爬限制绕过用 Cookie
GUSHIWEN_COOKIE = os.getenv("GUSHIWEN_COOKIE", "")

# User-Agent 池（避免被识别为爬虫）
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]

# ── 分层配置 ────────────────────────────────────────────
TIER_CONFIG_PATH = DATA_DIR / "tier_config.json"

# 每个 Tier 的诗词采集数量上限（根据用户要求：所有诗人最多搜集100首）
POEM_LIMIT = {
    1: 100,   # Tier1：最多 100
    2: 100,   # Tier2：最多 100
    3: 100,   # Tier3：最多 100
}

# ── 数据源 URL ──────────────────────────────────────────
GUSHIWEN_BASE = "https://so.gushiwen.cn"
GUSHIWEN_AUTHOR_LIST = "https://so.gushiwen.cn/authors/"
