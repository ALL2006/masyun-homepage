"""TTS 语音合成服务 - Edge-TTS 集成"""
import asyncio
import io
from typing import Optional
import edge_tts


class TTSService:
    """Edge-TTS 语音合成服务 - 免费的微软云语音"""

    # 可用的中文语音
    VOICES = {
        "xiaoxiao": "zh-CN-XiaoxiaoNeural",      # 晓晓 - 女声，自然活泼
        "yunxi": "zh-CN-YunxiNeural",            # 云希 - 男声，阳光
        "yunjian": "zh-CN-YunjianNeural",        # 云健 - 男声，成熟
        "xiaoyi": "zh-CN-XiaoyiNeural",          # 晓伊 - 女声，温柔
        "yunxiang": "zh-CN-YunxiangNeural",      # 云翔 - 男声，磁性
        "xiaochen": "zh-CN-XiaochenNeural",      # 晓辰 - 女声，新闻播报
        "xiaohan": "zh-CN-XiaohanNeural",        # 晓涵 - 女声，温柔
        "xiaomeng": "zh-CN-XiaomengNeural",      # 晓梦 - 女声，可爱
        "xiaomo": "zh-CN-XiaomoNeural",          # 晓墨 - 女声，知性
        "xiaoqiu": "zh-CN-XiaoqiuNeural",        # 晓秋 - 女声，温暖
        "xiaorui": "zh-CN-XiaoruiNeural",        # 晓睿 - 女声，活泼
        "xiaoshuang": "zh-CN-XiaoshuangNeural",  # 晓双 - 女声，儿童
        "xiaoxuan": "zh-CN-XiaoxuanNeural",      # 晓萱 - 女声，年轻
        "xiaoyan": "zh-CN-XiaoyanNeural",        # 晓妍 - 女声，活力
        "xiaoyou": "zh-CN-XiaoyouNeural",        # 晓悠 - 女声，儿童
        "yunfeng": "zh-CN-YunfengNeural",        # 云枫 - 男声，磁性
        "yunhao": "zh-CN-YunhaoNeural",          # 云皓 - 男声，活力
        "yunxia": "zh-CN-YunxiaNeural",          # 云夏 - 女声，活力
        "yunye": "zh-CN-YunyeNeural",            # 云野 - 男声，沉稳
        "yunze": "zh-CN-YunzeNeural",            # 云泽 - 男声，磁性
    }

    def __init__(self, default_voice: str = "xiaoxiao"):
        """
        初始化 TTS 服务

        Args:
            default_voice: 默认语音名称
        """
        self.default_voice = default_voice

    def get_voice_id(self, voice_name: Optional[str] = None) -> str:
        """
        获取语音 ID

        Args:
            voice_name: 语音名称，为 None 时使用默认语音

        Returns:
            Azure 语音 ID
        """
        name = voice_name or self.default_voice
        return self.VOICES.get(name, self.VOICES["xiaoxiao"])

    async def synthesize(
        self,
        text: str,
        voice: Optional[str] = None,
        rate: str = "+0%",
        volume: str = "+0%"
    ) -> bytes:
        """
        合成语音

        Args:
            text: 要合成的文本
            voice: 语音名称 (如 "xiaoxiao", "yunxi")
            rate: 语速调节 (-50% 到 +100%)
            volume: 音量调节 (-50% 到 +100%)

        Returns:
            MP3 音频数据
        """
        if not text.strip():
            return b""

        voice_id = self.get_voice_id(voice)

        try:
            communicate = edge_tts.Communicate(
                text=text,
                voice=voice_id,
                rate=rate,
                volume=volume
            )

            # 收集音频数据
            audio_data = io.BytesIO()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_data.write(chunk["data"])

            return audio_data.getvalue()

        except Exception as e:
            print(f"TTS 合成失败: {e}")
            raise

    async def synthesize_with_subtitles(
        self,
        text: str,
        voice: Optional[str] = None,
        rate: str = "+0%",
        volume: str = "+0%"
    ) -> tuple[bytes, list[dict]]:
        """
        合成语音并返回字幕时间戳

        Args:
            text: 要合成的文本
            voice: 语音名称
            rate: 语速调节
            volume: 音量调节

        Returns:
            (MP3 音频数据, 字幕时间戳列表)
        """
        if not text.strip():
            return b"", []

        voice_id = self.get_voice_id(voice)

        try:
            communicate = edge_tts.Communicate(
                text=text,
                voice=voice_id,
                rate=rate,
                volume=volume
            )

            audio_data = io.BytesIO()
            subtitles = []

            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_data.write(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    subtitles.append({
                        "text": chunk.get("text", ""),
                        "offset": chunk.get("offset", 0),
                        "duration": chunk.get("duration", 0)
                    })

            return audio_data.getvalue(), subtitles

        except Exception as e:
            print(f"TTS 合成失败: {e}")
            raise

    @staticmethod
    async def list_voices(language: str = "zh") -> list:
        """
        列出可用的语音

        Args:
            language: 语言代码 (zh, en 等)

        Returns:
            语音列表
        """
        try:
            voices = await edge_tts.list_voices()
            filtered = [
                {
                    "name": v["ShortName"],
                    "gender": v["Gender"],
                    "locale": v["Locale"]
                }
                for v in voices
                if v["Locale"].startswith(language)
            ]
            return filtered
        except Exception as e:
            print(f"获取语音列表失败: {e}")
            return []


# 单例
tts_service = TTSService()
