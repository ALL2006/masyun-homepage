"""数字人 API 路由"""
from fastapi import APIRouter, HTTPException, UploadFile, File
from fastapi.responses import Response
from pydantic import BaseModel
from typing import List, Dict, Optional
import io
import wave
import struct

from services.llm_service import llm_service
from services.tts_service import tts_service
from services.asr_service import asr_service

router = APIRouter()


# ========== 请求/响应模型 ==========

class ChatRequest(BaseModel):
    """对话请求"""
    message: str
    history: Optional[List[Dict[str, str]]] = None


class ChatResponse(BaseModel):
    """对话响应"""
    reply: str
    success: bool = True


class TTSRequest(BaseModel):
    """TTS 请求"""
    text: str
    voice: Optional[str] = "xiaoxiao"
    rate: Optional[str] = "+0%"
    volume: Optional[str] = "+0%"


class ASRResponse(BaseModel):
    """ASR 响应"""
    text: str
    success: bool = True


class StatusResponse(BaseModel):
    """服务状态响应"""
    llm_configured: bool
    tts_available: bool
    asr_configured: bool
    status: str


# ========== API 端点 ==========

@router.get("/status", response_model=StatusResponse)
async def get_status():
    """
    获取数字人服务状态
    """
    llm_ok = True  # DeepSeek 配置检查
    tts_ok = True  # Edge-TTS 始终可用
    asr_ok = asr_service.is_configured

    status = "ok" if (llm_ok and tts_ok) else "partial"

    return StatusResponse(
        llm_configured=llm_ok,
        tts_available=tts_ok,
        asr_configured=asr_ok,
        status=status
    )


@router.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    文本对话接口

    - **message**: 用户消息
    - **history**: 历史对话记录 (可选)
    """
    try:
        reply = await llm_service.chat(request.message, request.history)
        return ChatResponse(reply=reply, success=True)
    except Exception as e:
        return ChatResponse(reply=f"抱歉，出现了错误: {str(e)}", success=False)


@router.post("/tts")
async def text_to_speech(request: TTSRequest):
    """
    文本转语音接口

    - **text**: 要合成的文本
    - **voice**: 语音名称 (xiaoxiao, yunxi, xiaoyi 等)
    - **rate**: 语速 (-50% 到 +100%)
    - **volume**: 音量 (-50% 到 +100%)

    返回 MP3 音频数据
    """
    try:
        audio_data = await tts_service.synthesize(
            text=request.text,
            voice=request.voice,
            rate=request.rate,
            volume=request.volume
        )

        return Response(
            content=audio_data,
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "attachment; filename=speech.mp3"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS 合成失败: {str(e)}")


@router.post("/asr", response_model=ASRResponse)
async def speech_to_text(
    file: UploadFile = File(...),
    sample_rate: int = 16000
):
    """
    语音转文本接口

    - **file**: 音频文件 (WAV 格式，16kHz，16bit，单声道)
    - **sample_rate**: 采样率 (默认 16000)

    返回识别的文本
    """
    if not asr_service.is_configured:
        raise HTTPException(
            status_code=503,
            detail="ASR 服务未配置，请联系管理员设置讯飞 API 密钥"
        )

    try:
        # 读取上传的音频文件
        audio_bytes = await file.read()

        # 如果是 WAV 文件，提取 PCM 数据
        if file.filename and file.filename.lower().endswith('.wav'):
            audio_bytes = _extract_pcm_from_wav(audio_bytes)

        # 调用 ASR 服务
        text = await asr_service.transcribe(
            audio_data=audio_bytes,
            sample_rate=sample_rate
        )

        return ASRResponse(text=text, success=True)

    except Exception as e:
        return ASRResponse(text="", success=False)


@router.get("/voices")
async def list_voices(language: str = "zh"):
    """
    获取可用的 TTS 语音列表

    - **language**: 语言代码 (zh, en)
    """
    voices = await tts_service.list_voices(language)
    return {"voices": voices, "count": len(voices)}


@router.get("/voices/builtin")
async def list_builtin_voices():
    """获取内置的中文语音列表"""
    return {
        "voices": [
            {"name": "xiaoxiao", "display": "晓晓", "gender": "Female", "description": "自然活泼"},
            {"name": "yunxi", "display": "云希", "gender": "Male", "description": "阳光少年"},
            {"name": "xiaoyi", "display": "晓伊", "gender": "Female", "description": "温柔知性"},
            {"name": "yunjian", "display": "云健", "gender": "Male", "description": "成熟稳重"},
            {"name": "xiaohan", "display": "晓涵", "gender": "Female", "description": "温柔甜美"},
            {"name": "xiaomeng", "display": "晓梦", "gender": "Female", "description": "可爱活泼"},
            {"name": "yunfeng", "display": "云枫", "gender": "Male", "description": "磁性深沉"},
            {"name": "yunze", "display": "云泽", "gender": "Male", "description": "新闻播报"},
        ]
    }


# ========== 辅助函数 ==========

def _extract_pcm_from_wav(wav_bytes: bytes) -> bytes:
    """
    从 WAV 文件中提取 PCM 数据

    Args:
        wav_bytes: WAV 文件字节数据

    Returns:
        PCM 音频数据
    """
    with io.BytesIO(wav_bytes) as wav_io:
        with wave.open(wav_io, 'rb') as wav_file:
            # 读取 WAV 参数
            n_channels = wav_file.getnchannels()
            sample_width = wav_file.getsampwidth()
            framerate = wav_file.getframerate()
            n_frames = wav_file.getnframes()

            # 读取 PCM 数据
            pcm_data = wav_file.readframes(n_frames)

            # 如果是立体声，转换为单声道
            if n_channels == 2:
                pcm_data = _stereo_to_mono(pcm_data, sample_width)

            return pcm_data


def _stereo_to_mono(data: bytes, sample_width: int) -> bytes:
    """
    将立体声转换为单声道

    Args:
        data: 立体声 PCM 数据
        sample_width: 采样宽度 (字节)

    Returns:
        单声道 PCM 数据
    """
    if sample_width == 2:
        fmt = f"{len(data) // 4}h"
        samples = struct.unpack(fmt, data)
        mono = []
        for i in range(0, len(samples), 2):
            mono.append((samples[i] + samples[i + 1]) // 2)
        return struct.pack(f"{len(mono)}h", *mono)
    else:
        # 简单处理：取左声道
        return data[::2]
