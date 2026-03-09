"""配置管理"""
import os
from pathlib import Path
from typing import Optional

# 尝试加载 .env 文件
try:
    from dotenv import load_dotenv
    # 获取当前文件所在目录，然后找到 .env 文件
    env_path = Path(__file__).parent.parent / ".env"
    load_dotenv(env_path)
except ImportError:
    pass


class Settings:
    """应用配置"""

    # DeepSeek API 配置
    DEEPSEEK_API_KEY: str = os.getenv("DEEPSEEK_API_KEY", "")
    DEEPSEEK_BASE_URL: str = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
    DEEPSEEK_MODEL: str = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

    # AI 功能开关
    AI_ENABLED: bool = os.getenv("AI_ENABLED", "true").lower() == "true"
    AI_FALLBACK_ENABLED: bool = os.getenv("AI_FALLBACK_ENABLED", "true").lower() == "true"

    # 缓存配置
    AI_CACHE_ENABLED: bool = os.getenv("AI_CACHE_ENABLED", "true").lower() == "true"
    AI_CACHE_TTL: int = int(os.getenv("AI_CACHE_TTL", "3600"))  # 默认1小时

    @property
    def is_ai_configured(self) -> bool:
        """检查 AI 是否已配置"""
        return bool(self.DEEPSEEK_API_KEY)


settings = Settings()
