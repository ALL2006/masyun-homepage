"""简单内存缓存实现"""
import time
from typing import Any, Optional, Dict
import hashlib


class SimpleCache:
    """简单的内存缓存，用于减少 API 调用"""

    def __init__(self, default_ttl: int = 3600):
        """
        初始化缓存

        Args:
            default_ttl: 默认过期时间（秒）
        """
        self._cache: Dict[str, tuple] = {}  # key -> (value, expire_time)
        self._default_ttl = default_ttl

    def _generate_key(self, *args, **kwargs) -> str:
        """生成缓存键"""
        content = str(args) + str(sorted(kwargs.items()))
        return hashlib.md5(content.encode()).hexdigest()

    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        if key not in self._cache:
            return None

        value, expire_time = self._cache[key]
        if time.time() > expire_time:
            del self._cache[key]
            return None

        return value

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """设置缓存值"""
        expire_time = time.time() + (ttl or self._default_ttl)
        self._cache[key] = (value, expire_time)

    def get_or_set(self, key: str, factory, ttl: Optional[int] = None) -> Any:
        """
        获取缓存，如果不存在则通过 factory 函数创建

        Args:
            key: 缓存键
            factory: 创建值的函数（可以是同步或异步）
            ttl: 过期时间

        Returns:
            缓存值或新创建的值
        """
        cached = self.get(key)
        if cached is not None:
            return cached

        value = factory()
        self.set(key, value, ttl)
        return value

    def clear(self) -> None:
        """清空缓存"""
        self._cache.clear()

    def cleanup(self) -> int:
        """清理过期缓存，返回清理的数量"""
        now = time.time()
        expired_keys = [k for k, (_, exp) in self._cache.items() if now > exp]
        for key in expired_keys:
            del self._cache[key]
        return len(expired_keys)


# 全局缓存实例
fortune_cache = SimpleCache(default_ttl=3600)
