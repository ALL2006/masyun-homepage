"""AI 服务 - DeepSeek API 集成"""
import json
import re
import httpx
from typing import Dict, Any, Optional
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.config import settings
from utils.cache import fortune_cache


class AIService:
    """DeepSeek AI 服务封装"""

    def __init__(self):
        self.api_key = settings.DEEPSEEK_API_KEY
        self.base_url = settings.DEEPSEEK_BASE_URL
        self.model = settings.DEEPSEEK_MODEL
        self.timeout = 30.0

    async def generate_bazi_analysis(self, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        生成八字排盘 AI 分析

        Args:
            context: 八字数据上下文

        Returns:
            AI 分析结果，失败时返回 None
        """
        if not settings.is_ai_configured or not settings.AI_ENABLED:
            return None

        # 检查缓存
        cache_key = f"bazi_{context.get('solar_date', '')}_{context.get('gender', '')}"
        cached = fortune_cache.get(cache_key)
        if cached and settings.AI_CACHE_ENABLED:
            return cached

        prompt = self._build_bazi_prompt(context)

        try:
            response = await self._call_api(prompt)
            result = self._parse_bazi_response(response)

            if result and settings.AI_CACHE_ENABLED:
                fortune_cache.set(cache_key, result)

            return result
        except Exception as e:
            print(f"AI 分析失败: {e}")
            if settings.AI_FALLBACK_ENABLED:
                return self._get_bazi_fallback(context)
            return None

    async def generate_zodiac_fortune(self, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        生成生肖运势 AI 分析

        Args:
            context: 生肖数据上下文

        Returns:
            AI 运势结果，失败时返回 None
        """
        if not settings.is_ai_configured or not settings.AI_ENABLED:
            return None

        # 检查缓存
        cache_key = f"zodiac_{context.get('zodiac', '')}_{context.get('date', '')}"
        cached = fortune_cache.get(cache_key)
        if cached and settings.AI_CACHE_ENABLED:
            return cached

        prompt = self._build_zodiac_prompt(context)

        try:
            response = await self._call_api(prompt)
            result = self._parse_zodiac_response(response)

            if result and settings.AI_CACHE_ENABLED:
                fortune_cache.set(cache_key, result)

            return result
        except Exception as e:
            print(f"AI 分析失败: {e}")
            if settings.AI_FALLBACK_ENABLED:
                return self._get_zodiac_fallback(context)
            return None

    async def generate_constellation_fortune(self, context: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        生成星座运势 AI 分析

        Args:
            context: 星座数据上下文

        Returns:
            AI 运势结果，失败时返回 None
        """
        if not settings.is_ai_configured or not settings.AI_ENABLED:
            return None

        # 检查缓存
        cache_key = f"constellation_{context.get('sign', '')}_{context.get('date', '')}"
        cached = fortune_cache.get(cache_key)
        if cached and settings.AI_CACHE_ENABLED:
            return cached

        prompt = self._build_constellation_prompt(context)

        try:
            response = await self._call_api(prompt)
            result = self._parse_constellation_response(response)

            if result and settings.AI_CACHE_ENABLED:
                fortune_cache.set(cache_key, result)

            return result
        except Exception as e:
            print(f"AI 分析失败: {e}")
            if settings.AI_FALLBACK_ENABLED:
                return self._get_constellation_fallback(context)
            return None

    async def _call_api(self, prompt: str) -> str:
        """调用 DeepSeek API"""
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY 未配置")

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": self._get_system_prompt()},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.7,
                    "max_tokens": 2000
                }
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]

    def _get_system_prompt(self) -> str:
        """获取系统提示词"""
        return """你是一位专业的命理分析师，精通八字、生肖、星座等传统命理学。
请根据用户提供的信息，给出专业、积极、有建设性的分析。

要求：
1. 语言温和亲切，通俗易懂，避免过于玄奥的术语
2. 分析要具体实用，给出可操作的建议
3. 保持积极正面的态度，传递正能量
4. 严格按照要求的 JSON 格式输出，不要添加任何额外的文字说明"""

    # ==================== 八字相关 ====================

    def _build_bazi_prompt(self, context: Dict) -> str:
        """构建八字分析提示词"""
        bazi = context.get("bazi", {})
        wuxing = context.get("wuxing", {})

        return f"""请根据以下八字信息，生成一份详细的命理分析：

【基本信息】
- 出生日期: {context.get('solar_date', '')}
- 农历日期: {context.get('lunar_date', '')}
- 八字四柱:
  * 年柱: {bazi.get('year', {}).get('gan', '')}{bazi.get('year', {}).get('zhi', '')}
  * 月柱: {bazi.get('month', {}).get('gan', '')}{bazi.get('month', {}).get('zhi', '')}
  * 日柱: {bazi.get('day', {}).get('gan', '')}{bazi.get('day', {}).get('zhi', '')}
  * 时柱: {bazi.get('hour', {}).get('gan', '')}{bazi.get('hour', {}).get('zhi', '')}
- 五行分布: 金{wuxing.get('金', 0)}个、木{wuxing.get('木', 0)}个、水{wuxing.get('水', 0)}个、火{wuxing.get('火', 0)}个、土{wuxing.get('土', 0)}个
- 生肖: {context.get('shengxiao', '')}
- 星座: {context.get('xingzuo', '')}
- 性别: {'男' if context.get('gender') == 'male' else '女'}

请以 JSON 格式输出以下内容（不要添加 markdown 代码块标记）：
{{
    "personality": "性格特质分析（150-200字，描述核心性格特点、优势和需要注意的方面）",
    "career": "事业方向建议（100-150字，包括适合的行业、发展建议）",
    "relationship": "感情婚姻分析（100-150字，包括感情特点和择偶建议）",
    "wealth": "财运分析（100-150字，包括财运特点和理财建议）",
    "health": "健康提醒（50-100字，需要注意的健康方面）",
    "advice": "综合建议（100-150字，给出实用的生活建议和人生指引）",
    "lucky_elements": {{
        "colors": ["幸运颜色1", "幸运颜色2"],
        "numbers": ["幸运数字1", "幸运数字2"],
        "directions": ["有利方位1", "有利方位2"]
    }}
}}"""

    def _parse_bazi_response(self, response: str) -> Optional[Dict[str, Any]]:
        """解析八字 AI 响应"""
        try:
            # 尝试提取 JSON
            json_str = self._extract_json(response)
            if json_str:
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass

        # 如果解析失败，返回 None
        return None

    def _get_bazi_fallback(self, context: Dict) -> Dict[str, Any]:
        """八字分析降级模板"""
        wuxing = context.get("wuxing", {})
        dominant = max(wuxing.items(), key=lambda x: x[1])[0] if wuxing else "木"

        personality_map = {
            "金": "性格刚毅果断，做事雷厉风行，有很强的执行力和领导才能。为人正直，讲究原则，但有时过于直接。",
            "木": "性格温和善良，富有同情心和正义感。做事有条理，追求成长和进步，但有时优柔寡断。",
            "水": "性格聪明机智，思维敏捷，善于变通。为人灵活，适应能力强，但有时缺乏坚持。",
            "火": "性格热情开朗，充满活力和创造力。做事积极主动，感染力强，但有时急躁冲动。",
            "土": "性格稳重踏实，忠诚可靠。做事有耐心，责任心强，但有时过于保守。"
        }

        return {
            "personality": personality_map.get(dominant, "性格温和稳重，待人和善。"),
            "career": "适合从事稳定发展的行业，建议脚踏实地，逐步积累经验和资源。保持学习的心态，不断提升自己的专业能力。",
            "relationship": "感情方面建议保持真诚，与伴侣多沟通交流。单身者宜多参加社交活动，扩大交友圈。",
            "wealth": "财运平稳，建议采取稳健的理财策略，量入为出，避免冒险投资。适合长期规划。",
            "health": "注意作息规律，保持良好的生活习惯。适当运动，劳逸结合。",
            "advice": "保持积极乐观的心态，把握机遇，脚踏实地。人生路上，稳扎稳打方能行稳致远。",
            "lucky_elements": {
                "colors": ["蓝色", "绿色"],
                "numbers": ["3", "8"],
                "directions": ["东方", "东南方"]
            }
        }

    # ==================== 生肖相关 ====================

    def _build_zodiac_prompt(self, context: Dict) -> str:
        """构建生肖运势提示词"""
        return f"""请为{context.get('zodiac', '')}生肖的人生成今日（{context.get('date', '')}）的运势分析。

请以 JSON 格式输出以下内容（不要添加 markdown 代码块标记）：
{{
    "fortune_level": {{
        "overall": "综合运势等级（从以下选择：平稳发展、稳中有升、运势良好、运势旺盛、大吉大利）",
        "love": "爱情运势等级（从以下选择：平平淡淡、暗送秋波、桃花初现、桃花朵朵开、良缘天定）",
        "career": "事业运势等级（从以下选择：按部就班、小有进展、稳步前进、事业腾飞、鸿运当头）",
        "wealth": "财富运势等级（从以下选择：量入为出、小有收获、财路渐开、财源广进、财源滚滚）"
    }},
    "description": {{
        "overall": "综合运势详细分析（100-150字，结合生肖特点给出今日整体运势分析）",
        "love": "爱情运势详细分析（80-120字，给出感情方面的具体建议）",
        "career": "事业运势详细分析（80-120字，给出工作方面的具体建议）",
        "wealth": "财富运势详细分析（80-120字，给出财运和理财方面的建议）"
    }},
    "ai_insight": "AI 温馨寄语（50-80字的鼓励话语，传递正能量）",
    "lucky": {{
        "color": "今日幸运颜色",
        "number": "今日幸运数字",
        "direction": "今日有利方位"
    }},
    "tips": ["建议1", "建议2", "建议3"]
}}

输出要求：
1. 必须是有效的 JSON 格式
2. 内容积极正面，传递正能量
3. 结合该生肖的性格特点进行分析"""

    def _parse_zodiac_response(self, response: str) -> Optional[Dict[str, Any]]:
        """解析生肖 AI 响应"""
        try:
            json_str = self._extract_json(response)
            if json_str:
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass
        return None

    def _get_zodiac_fallback(self, context: Dict) -> Dict[str, Any]:
        """生肖运势降级模板"""
        zodiac = context.get("zodiac", "鼠")

        # 运势等级映射
        level_map = {
            "鼠": ("运势良好", "桃花初现", "稳步前进", "财路渐开"),
            "牛": ("稳中有升", "暗送秋波", "小有进展", "小有收获"),
            "虎": ("运势旺盛", "桃花朵朵开", "事业腾飞", "财源广进"),
            "兔": ("运势良好", "桃花初现", "稳步前进", "财路渐开"),
            "龙": ("大吉大利", "良缘天定", "鸿运当头", "财源滚滚"),
            "蛇": ("稳中有升", "暗送秋波", "小有进展", "小有收获"),
            "马": ("运势旺盛", "桃花朵朵开", "事业腾飞", "财源广进"),
            "羊": ("运势良好", "桃花初现", "稳步前进", "财路渐开"),
            "猴": ("运势旺盛", "桃花朵朵开", "事业腾飞", "财源广进"),
            "鸡": ("稳中有升", "暗送秋波", "小有进展", "小有收获"),
            "狗": ("运势良好", "桃花初现", "稳步前进", "财路渐开"),
            "猪": ("大吉大利", "良缘天定", "鸿运当头", "财源滚滚")
        }

        levels = level_map.get(zodiac, ("运势良好", "桃花初现", "稳步前进", "财路渐开"))

        return {
            "fortune_level": {
                "overall": levels[0],
                "love": levels[1],
                "career": levels[2],
                "wealth": levels[3]
            },
            "description": {
                "overall": f"今日{zodiac}生肖整体运势平稳，适合处理日常事务，保持积极心态。",
                "love": "感情方面宜多沟通，单身者可多参加社交活动。",
                "career": "工作中保持专注，与同事协作顺畅，有望取得进展。",
                "wealth": "财运平稳，适合稳健理财，避免冲动消费。"
            },
            "ai_insight": f"{zodiac}生肖的你，今天保持积极心态，好运自然来！",
            "lucky": {
                "color": "蓝色",
                "number": "8",
                "direction": "东方"
            },
            "tips": ["保持乐观心态", "多与朋友交流", "注意休息"]
        }

    # ==================== 星座相关 ====================

    def _build_constellation_prompt(self, context: Dict) -> str:
        """构建星座运势提示词"""
        return f"""请为{context.get('sign', '')}生成今日（{context.get('date', '')}）的运势分析。

【星座信息】
- 日期范围: {context.get('date_range', '')}
- 元素属性: {context.get('element', '')}
- 守护星: {context.get('ruler', '')}

请以 JSON 格式输出以下内容（不要添加 markdown 代码块标记）：
{{
    "fortune_level": {{
        "overall": "综合运势等级（从以下选择：平稳、良好、旺盛、极佳）",
        "love": "爱情运势等级（从以下选择：平淡、有缘、甜蜜、火热）",
        "career": "事业运势等级（从以下选择：平稳、顺利、突破、辉煌）",
        "wealth": "财富运势等级（从以下选择：普通、小财、旺财、暴富）"
    }},
    "description": {{
        "overall": "综合运势详细分析（100-150字，结合星座特质进行分析）",
        "love": "爱情运势详细分析（80-120字）",
        "career": "事业运势详细分析（80-120字）",
        "wealth": "财富运势详细分析（80-120字）"
    }},
    "ai_insight": "AI 温馨寄语（50-80字的鼓励话语）",
    "lucky": {{
        "color": "今日幸运颜色",
        "number": "今日幸运数字",
        "direction": "今日有利方位",
        "time": "今日幸运时段"
    }},
    "daily_affirmation": "每日箴言（一句正能量的话，20字以内）"
}}

输出要求：
1. 必须是有效的 JSON 格式
2. 内容积极正面
3. 结合星座特质进行分析"""

    def _parse_constellation_response(self, response: str) -> Optional[Dict[str, Any]]:
        """解析星座 AI 响应"""
        try:
            json_str = self._extract_json(response)
            if json_str:
                return json.loads(json_str)
        except json.JSONDecodeError:
            pass
        return None

    def _get_constellation_fallback(self, context: Dict) -> Dict[str, Any]:
        """星座运势降级模板"""
        sign = context.get("sign", "白羊座")

        affirmations = {
            "白羊座": "勇敢前行，成功属于敢于尝试的人。",
            "金牛座": "稳扎稳打，美好需要时间沉淀。",
            "双子座": "保持好奇，世界因你而精彩。",
            "巨蟹座": "温柔以待，内心强大才能守护所爱。",
            "狮子座": "自信闪耀，你是自己人生的主角。",
            "处女座": "追求完美，细节决定成败。",
            "天秤座": "和谐之美，平衡是人生的艺术。",
            "天蝎座": "洞察真相，智慧是最好的武器。",
            "射手座": "自由飞翔，远方有更美的风景。",
            "摩羯座": "脚踏实地，每一步都是向上的台阶。",
            "水瓶座": "独树一帜，创新改变世界。",
            "双鱼座": "心怀梦想，想象力创造奇迹。"
        }

        return {
            "fortune_level": {
                "overall": "良好",
                "love": "有缘",
                "career": "顺利",
                "wealth": "小财"
            },
            "description": {
                "overall": f"今日{sign}整体运势良好，适合开展新计划，保持积极乐观的心态。",
                "love": "感情方面有不错的缘分，单身者有望遇到心仪对象。",
                "career": "工作中表现出色，有机会得到认可，保持专注。",
                "wealth": "财运平稳，有意外小财，适合稳健投资。"
            },
            "ai_insight": f"{sign}的你，今天充满正能量，把握机遇！",
            "lucky": {
                "color": "蓝色",
                "number": "7",
                "direction": "南方",
                "time": "下午3-5点"
            },
            "daily_affirmation": affirmations.get(sign, "相信自己，今天会是美好的一天。")
        }

    # ==================== 工具方法 ====================

    def _extract_json(self, text: str) -> Optional[str]:
        """从文本中提取 JSON 字符串"""
        # 尝试直接解析
        text = text.strip()

        # 移除可能的 markdown 代码块标记
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1] == "```" else lines[1:])

        # 尝试找到 JSON 对象
        start = text.find("{")
        end = text.rfind("}")

        if start != -1 and end != -1:
            return text[start:end + 1]

        return None


# 全局 AI 服务实例
ai_service = AIService()
