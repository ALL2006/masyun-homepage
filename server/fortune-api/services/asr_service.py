"""ASR 语音识别服务 - 讯飞语音 API 集成"""
import hashlib
import hmac
import base64
import json
import time
from datetime import datetime
from urllib.parse import urlencode, urlparse
import websockets
import struct
import os
from typing import Optional, AsyncGenerator

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


class ASRService:
    """讯飞语音识别服务 - 实时语音转文字"""

    def __init__(self):
        # 讯飞语音识别配置
        self.app_id = os.getenv("XUNFEI_ASR_APPID", "")
        self.api_key = os.getenv("XUNFEI_ASR_API_KEY", "")
        self.api_secret = os.getenv("XUNFEI_ASR_API_SECRET", "")

        # WebSocket 地址
        self.ws_url = "wss://iat-api.xfyun.cn/v2/iat"

    @property
    def is_configured(self) -> bool:
        """检查是否已配置"""
        return bool(self.app_id and self.api_key and self.api_secret)

    def _create_url(self) -> str:
        """
        生成鉴权 URL

        Returns:
            带鉴权参数的 WebSocket URL
        """
        # 生成 RFC1123 格式的时间戳
        now = datetime.utcnow()
        date = now.strftime('%a, %d %b %Y %H:%M:%S GMT')

        # 拼接签名字符串
        signature_origin = f"host: iat-api.xfyun.cn\ndate: {date}\nGET /v2/iat HTTP/1.1"
        signature_sha = hmac.new(
            self.api_secret.encode('utf-8'),
            signature_origin.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        signature = base64.b64encode(signature_sha).decode(encoding='utf-8')

        authorization_origin = f'api_key="{self.api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature}"'
        authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode(encoding='utf-8')

        # 拼接鉴权参数
        params = {
            "authorization": authorization,
            "date": date,
            "host": "iat-api.xfyun.cn"
        }

        return self.ws_url + "?" + urlencode(params)

    async def transcribe(
        self,
        audio_data: bytes,
        audio_format: str = "raw",
        sample_rate: int = 16000,
        encoding: str = "raw"
    ) -> str:
        """
        语音识别

        Args:
            audio_data: 音频数据 (PCM 格式)
            audio_format: 音频格式 (raw, speex, speex-wb)
            sample_rate: 采样率 (8000, 16000)
            encoding: 编码格式 (raw, speex, speex-wb)

        Returns:
            识别结果文本
        """
        if not self.is_configured:
            raise ValueError("讯飞 ASR 未配置，请设置 XUNFEI_ASR_APPID, XUNFEI_ASR_API_KEY, XUNFEI_ASR_API_SECRET")

        ws_url = self._create_url()
        result_text = ""

        try:
            async with websockets.connect(ws_url) as ws:
                # 发送开始帧
                start_frame = {
                    "common": {
                        "app_id": self.app_id
                    },
                    "business": {
                        "language": "zh_cn",
                        "domain": "iat",
                        "accent": "mandarin",
                        "vad_eos": 2000,
                        "dwa": "wpgs"  # 动态修正
                    },
                    "data": {
                        "status": 0,  # 首帧
                        "format": audio_format,
                        "encoding": encoding,
                        "audio": base64.b64encode(audio_data[:1280]).decode('utf-8')
                    }
                }
                await ws.send(json.dumps(start_frame))

                # 分帧发送音频数据
                frame_size = 1280
                audio_chunks = [
                    audio_data[i:i + frame_size]
                    for i in range(1280, len(audio_data), frame_size)
                ]

                for i, chunk in enumerate(audio_chunks):
                    status = 2 if i == len(audio_chunks) - 1 else 1
                    data_frame = {
                        "data": {
                            "status": status,
                            "format": audio_format,
                            "encoding": encoding,
                            "audio": base64.b64encode(chunk).decode('utf-8')
                        }
                    }
                    await ws.send(json.dumps(data_frame))

                    # 接收识别结果
                    try:
                        response = await asyncio.wait_for(ws.recv(), timeout=0.5)
                        result = json.loads(response)
                        if result.get("code") == 0:
                            for ws_result in result.get("data", {}).get("result", {}).get("ws", []):
                                for word in ws_result.get("cw", []):
                                    result_text += word.get("w", "")
                    except asyncio.TimeoutError:
                        pass

                # 继续接收剩余结果
                while True:
                    try:
                        response = await asyncio.wait_for(ws.recv(), timeout=2)
                        result = json.loads(response)
                        if result.get("code") == 0:
                            for ws_result in result.get("data", {}).get("result", {}).get("ws", []):
                                for word in ws_result.get("cw", []):
                                    result_text += word.get("w", "")
                            if result.get("data", {}).get("status") == 2:
                                break
                    except asyncio.TimeoutError:
                        break

            return result_text

        except Exception as e:
            print(f"ASR 识别失败: {e}")
            raise

    async def transcribe_stream(
        self,
        audio_generator: AsyncGenerator[bytes, None],
        audio_format: str = "raw",
        sample_rate: int = 16000
    ) -> AsyncGenerator[str, None]:
        """
        流式语音识别

        Args:
            audio_generator: 音频数据生成器
            audio_format: 音频格式
            sample_rate: 采样率

        Yields:
            识别结果片段
        """
        if not self.is_configured:
            yield "讯飞 ASR 未配置"
            return

        ws_url = self._create_url()
        result_text = ""
        first_chunk = True

        try:
            async with websockets.connect(ws_url) as ws:
                async for audio_chunk in audio_generator:
                    # 确定帧状态
                    if first_chunk:
                        status = 0
                        first_chunk = False
                    else:
                        status = 1

                    # 发送数据帧
                    frame = {
                        "common": {"app_id": self.app_id},
                        "business": {
                            "language": "zh_cn",
                            "domain": "iat",
                            "accent": "mandarin",
                            "vad_eos": 2000
                        },
                        "data": {
                            "status": status,
                            "format": audio_format,
                            "encoding": "raw",
                            "audio": base64.b64encode(audio_chunk).decode('utf-8')
                        }
                    }
                    await ws.send(json.dumps(frame))

                    # 接收结果
                    try:
                        response = await asyncio.wait_for(ws.recv(), timeout=0.1)
                        result = json.loads(response)
                        if result.get("code") == 0:
                            partial = ""
                            for ws_result in result.get("data", {}).get("result", {}).get("ws", []):
                                for word in ws_result.get("cw", []):
                                    partial += word.get("w", "")
                            if partial:
                                result_text += partial
                                yield partial
                    except asyncio.TimeoutError:
                        pass

                # 发送结束帧
                end_frame = {"data": {"status": 2, "format": audio_format, "encoding": "raw", "audio": ""}}
                await ws.send(json.dumps(end_frame))

                # 接收最后的结果
                while True:
                    try:
                        response = await asyncio.wait_for(ws.recv(), timeout=2)
                        result = json.loads(response)
                        if result.get("code") == 0:
                            partial = ""
                            for ws_result in result.get("data", {}).get("result", {}).get("ws", []):
                                for word in ws_result.get("cw", []):
                                    partial += word.get("w", "")
                            if partial:
                                result_text += partial
                                yield partial
                            if result.get("data", {}).get("status") == 2:
                                break
                    except asyncio.TimeoutError:
                        break

        except Exception as e:
            print(f"流式 ASR 失败: {e}")
            yield f"识别错误: {str(e)}"


import asyncio

# 单例
asr_service = ASRService()
