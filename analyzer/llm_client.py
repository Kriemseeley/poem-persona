"""
LLM 客户端统一封装
支持 DeepSeek / Qwen / Claude / OpenAI 四个 Provider
DeepSeek 和 Qwen 均兼容 OpenAI SDK 接口，统一调用
"""
import json
import logging
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).parent.parent))
from config.settings import (
    LLM_PROVIDER, LLM_MODELS,
    DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL,
    QWEN_API_KEY, QWEN_BASE_URL,
    CLAUDE_API_KEY, OPENAI_API_KEY,
)

logger = logging.getLogger(__name__)


def _get_openai_compatible_client(base_url: str, api_key: str):
    """
    创建兼容 OpenAI 接口的客户端
    DeepSeek 和 Qwen 都兼容 OpenAI SDK
    """
    try:
        from openai import OpenAI
        return OpenAI(api_key=api_key, base_url=base_url)
    except ImportError:
        raise ImportError("请安装 openai 库：pip install openai")


def _get_claude_client():
    try:
        import anthropic
        return anthropic.Anthropic(api_key=CLAUDE_API_KEY)
    except ImportError:
        raise ImportError("请安装 anthropic 库：pip install anthropic")


class LLMClient:
    """
    统一 LLM 客户端
    自动根据 LLM_PROVIDER 选择对应的 API
    """

    def __init__(self, provider: str = None, tier: int = 1):
        self.provider = provider or LLM_PROVIDER
        self.tier = tier
        tier_key = f"tier{tier}"
        self.model = LLM_MODELS.get(self.provider, {}).get(tier_key, "deepseek-chat")
        self._client = None
        self._init_client()
        logger.info(f"LLM 客户端初始化：provider={self.provider}, model={self.model}")

    def _init_client(self):
        """根据 provider 初始化对应的客户端"""
        if self.provider == "deepseek":
            if not DEEPSEEK_API_KEY:
                raise ValueError("DEEPSEEK_API_KEY 未设置，请在 .env 文件中配置")
            self._client = _get_openai_compatible_client(DEEPSEEK_BASE_URL, DEEPSEEK_API_KEY)

        elif self.provider == "qwen":
            if not QWEN_API_KEY:
                raise ValueError("QWEN_API_KEY 未设置，请在 .env 文件中配置")
            self._client = _get_openai_compatible_client(QWEN_BASE_URL, QWEN_API_KEY)

        elif self.provider == "openai":
            if not OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY 未设置，请在 .env 文件中配置")
            self._client = _get_openai_compatible_client(
                "https://api.openai.com/v1", OPENAI_API_KEY
            )

        elif self.provider == "claude":
            if not CLAUDE_API_KEY:
                raise ValueError("CLAUDE_API_KEY 未设置，请在 .env 文件中配置")
            self._client = _get_claude_client()

        else:
            raise ValueError(f"不支持的 LLM Provider: {self.provider}")

    def chat(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 2048,
    ) -> str:
        """
        发送对话请求，返回模型的文本回复
        temperature 低（0.3）保证分析结果稳定
        """
        try:
            if self.provider == "claude":
                return self._claude_chat(system_prompt, user_prompt, temperature, max_tokens)
            else:
                return self._openai_compatible_chat(system_prompt, user_prompt, temperature, max_tokens)
        except Exception as e:
            logger.error(f"LLM 请求失败（{self.provider}/{self.model}）: {e}")
            raise

    def _openai_compatible_chat(
        self, system_prompt: str, user_prompt: str,
        temperature: float, max_tokens: int
    ) -> str:
        """DeepSeek / Qwen / OpenAI 统一调用"""
        resp = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content.strip()

    def _claude_chat(
        self, system_prompt: str, user_prompt: str,
        temperature: float, max_tokens: int
    ) -> str:
        """Claude 调用"""
        resp = self._client.messages.create(
            model=self.model,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return resp.content[0].text.strip()

    def chat_json(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.3,
        max_tokens: int = 2048,
    ) -> dict[str, Any]:
        """
        发送请求并解析为 JSON 对象
        如果解析失败，返回 {"error": "...", "raw": "..."}
        """
        raw = self.chat(system_prompt, user_prompt, temperature, max_tokens)
        # 尝试提取 JSON 块
        try:
            # 先尝试直接解析
            return json.loads(raw)
        except json.JSONDecodeError:
            pass

        # 尝试提取 markdown 代码块中的 JSON
        import re
        match = re.search(r"```(?:json)?\s*([\s\S]+?)\s*```", raw)
        if match:
            try:
                return json.loads(match.group(1))
            except json.JSONDecodeError:
                pass

        logger.warning(f"JSON 解析失败，返回原始文本")
        return {"error": "json_parse_failed", "raw": raw}
