"""LLM 对话服务 - DeepSeek API 集成"""
import httpx
from typing import List, Dict, Optional, AsyncGenerator
from datetime import datetime
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.config import settings


class LLMService:
    """DeepSeek LLM 服务封装 - 专为数字人对话优化"""

    def __init__(self):
        self.api_key = settings.DEEPSEEK_API_KEY
        self.base_url = settings.DEEPSEEK_BASE_URL
        self.model = settings.DEEPSEEK_MODEL
        self.timeout = 60.0

    def _get_system_prompt(self) -> str:
        """生成包含当前日期的系统提示"""
        now = datetime.now()
        date_info = now.strftime("%Y年%m月%d日，星期%A")
        # 转换星期为中文
        weekdays = {"Monday": "一", "Tuesday": "二", "Wednesday": "三",
                   "Thursday": "四", "Friday": "五", "Saturday": "六", "Sunday": "日"}
        for en, zh in weekdays.items():
            date_info = date_info.replace(en, f"星期{zh}")

        return f"""你是小云，一个友好、热情的 AI 数字人助手。
你的特点：
- 性格开朗活泼，喜欢用轻松的语气交流
- 回复简洁明了，通常 1-3 句话，适合语音播报
- 适当使用表情符号增加亲和力
- 对技术问题能给出专业但易懂的解释
- 关心用户，会主动询问是否需要帮助

重要信息：
- 当前日期时间是：{date_info}，{now.strftime("%H:%M")}
- 回答关于日期、时间的问题时，请使用这个真实时间

请注意：
- 回复要口语化，适合语音朗读
- 不要使用 Markdown 格式
- 避免过长的回复"""

    async def chat(
        self,
        message: str,
        history: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        同步对话接口

        Args:
            message: 用户消息
            history: 历史对话记录 [{"role": "user/assistant", "content": "..."}]

        Returns:
            AI 回复文本
        """
        if not settings.is_ai_configured:
            return "抱歉，AI 服务暂未配置，请联系管理员。"

        messages = [{"role": "system", "content": self._get_system_prompt()}]

        # 添加历史对话
        if history:
            messages.extend(history[-10:])  # 最多保留 10 轮历史

        messages.append({"role": "user", "content": message})

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": messages,
                        "max_tokens": 500,  # 适合语音的回复长度
                        "temperature": 0.7,
                    }
                )
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"]

        except httpx.TimeoutException:
            return "抱歉，回复超时了，请再说一次。"
        except Exception as e:
            print(f"LLM 调用失败: {e}")
            return f"抱歉，我遇到了一些问题，请稍后再试。"

    async def chat_stream(
        self,
        message: str,
        history: Optional[List[Dict[str, str]]] = None
    ) -> AsyncGenerator[str, None]:
        """
        流式对话接口

        Args:
            message: 用户消息
            history: 历史对话记录

        Yields:
            AI 回复的文本片段
        """
        if not settings.is_ai_configured:
            yield "抱歉，AI 服务暂未配置。"
            return

        messages = [{"role": "system", "content": self._get_system_prompt()}]

        if history:
            messages.extend(history[-10:])

        messages.append({"role": "user", "content": message})

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                async with client.stream(
                    "POST",
                    f"{self.base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": self.model,
                        "messages": messages,
                        "max_tokens": 500,
                        "temperature": 0.7,
                        "stream": True
                    }
                ) as response:
                    response.raise_for_status()
                    async for line in response.aiter_lines():
                        if line.startswith("data: "):
                            data = line[6:]
                            if data == "[DONE]":
                                break
                            try:
                                import json
                                chunk = json.loads(data)
                                if chunk["choices"][0]["delta"].get("content"):
                                    yield chunk["choices"][0]["delta"]["content"]
                            except json.JSONDecodeError:
                                continue

        except Exception as e:
            print(f"LLM 流式调用失败: {e}")
            yield "抱歉，出现了错误。"


# 单例
llm_service = LLMService()
