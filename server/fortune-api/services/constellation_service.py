"""星座运势服务"""
import random
from datetime import datetime
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.ai_service import ai_service


class ConstellationService:
    SIGNS = {
        "白羊座": {"dates": "3月21日-4月19日", "element": "火象", "ruler": "火星"},
        "金牛座": {"dates": "4月20日-5月20日", "element": "土象", "ruler": "金星"},
        "双子座": {"dates": "5月21日-6月21日", "element": "风象", "ruler": "水星"},
        "巨蟹座": {"dates": "6月22日-7月22日", "element": "水象", "ruler": "月亮"},
        "狮子座": {"dates": "7月23日-8月22日", "element": "火象", "ruler": "太阳"},
        "处女座": {"dates": "8月23日-9月22日", "element": "土象", "ruler": "水星"},
        "天秤座": {"dates": "9月23日-10月23日", "element": "风象", "ruler": "金星"},
        "天蝎座": {"dates": "10月24日-11月22日", "element": "水象", "ruler": "冥王星"},
        "射手座": {"dates": "11月23日-12月21日", "element": "火象", "ruler": "木星"},
        "摩羯座": {"dates": "12月22日-1月19日", "element": "土象", "ruler": "土星"},
        "水瓶座": {"dates": "1月20日-2月18日", "element": "风象", "ruler": "天王星"},
        "双鱼座": {"dates": "2月19日-3月20日", "element": "水象", "ruler": "海王星"}
    }

    # 运势等级描述
    FORTUNE_LEVELS = {
        "overall": ["平稳", "良好", "旺盛", "极佳"],
        "love": ["平淡", "有缘", "甜蜜", "火热"],
        "career": ["平稳", "顺利", "突破", "辉煌"],
        "wealth": ["普通", "小财", "旺财", "暴富"]
    }

    FORTUNE_TEMPLATES = {
        "白羊座": {
            "overall": "今天充满活力，适合开展新计划。行动力强，但需注意耐心。",
            "love": "热情如火，单身者桃花运旺。有伴侣者宜多表达爱意。",
            "career": "事业心强，适合竞争或挑战性工作。领导力得到展现。",
            "wealth": "财运活跃，但需避免冲动消费。投资宜谨慎。"
        },
        "金牛座": {
            "overall": "今天稳扎稳打，适合处理财务或实际事务。耐心是关键。",
            "love": "感情稳定发展，适合深入交流。单身者有望遇到靠谱对象。",
            "career": "工作踏实可靠，成果逐步显现。适合长期规划。",
            "wealth": "财运稳健，适合储蓄或稳健投资。有意外小财。"
        },
        "双子座": {
            "overall": "今天思维活跃，沟通顺畅。适合学习新知识或社交活动。",
            "love": "魅力四射，社交运旺。单身者有邂逅机会。",
            "career": "创意十足，适合创意类工作。沟通协调能力强。",
            "wealth": "财运起伏，需谨慎理财。有赚快钱的机会但风险较大。"
        },
        "巨蟹座": {
            "overall": "今天情感丰富，适合关注家庭和内心世界。直觉敏锐。",
            "love": "感情细腻，家庭观念强。单身者有温暖的邂逅。",
            "career": "工作认真负责，团队协作良好。适合关怀类工作。",
            "wealth": "财运平稳，适合家庭理财。有来自家人的财运。"
        },
        "狮子座": {
            "overall": "今天自信满满，魅力四射。适合表现自我，吸引关注。",
            "love": "热情大方，异性缘佳。有伴侣者感情甜蜜。",
            "career": "事业运势强劲，有表现机会。领导力得到认可。",
            "wealth": "财运旺盛，有意外收入。但需控制开销。"
        },
        "处女座": {
            "overall": "今天注重细节，做事完美。适合整理、规划类事务。",
            "love": "感情认真负责，追求完美。单身者有优质缘分。",
            "career": "工作细致入微，成果出色。适合分析研究类工作。",
            "wealth": "财运稳健，理财有方。适合精打细算。"
        },
        "天秤座": {
            "overall": "今天人际关系和谐，审美能力强。适合社交或艺术活动。",
            "love": "魅力十足，桃花旺盛。有伴侣者感情和谐。",
            "career": "工作协调能力强，团队合作顺利。有贵人相助。",
            "wealth": "财运平稳，有合作生财的机会。"
        },
        "天蝎座": {
            "overall": "今天洞察力强，直觉敏锐。适合深入研究或分析。",
            "love": "感情深沉专一，有神秘魅力。单身者有深度邂逅。",
            "career": "工作专注深入，有突破性进展。适合研究类工作。",
            "wealth": "财运隐秘，有意外之财。投资眼光独到。"
        },
        "射手座": {
            "overall": "今天乐观开朗，向往自由。适合外出或学习新事物。",
            "love": "热情奔放，桃花旺盛。单身者有浪漫邂逅。",
            "career": "事业心强，有拓展机会。适合跨领域发展。",
            "wealth": "财运活跃，有意外收入。但需避免冒险投资。"
        },
        "摩羯座": {
            "overall": "今天务实稳重，事业心强。适合规划和执行长期目标。",
            "love": "感情认真负责，追求稳定。单身者有成熟缘分。",
            "career": "工作勤奋努力，有升职机会。领导赏识。",
            "wealth": "财运稳健，收入稳定增长。适合长期投资。"
        },
        "水瓶座": {
            "overall": "今天创意无限，思维独特。适合创新或独立工作。",
            "love": "独立自主，有独特魅力。单身者有意外邂逅。",
            "career": "工作有创新突破，适合科技或创意领域。",
            "wealth": "财运起伏，有意外之财。投资需独立判断。"
        },
        "双鱼座": {
            "overall": "今天感性丰富，直觉敏锐。适合艺术或心灵类活动。",
            "love": "浪漫多情，有艺术气质。单身者有浪漫邂逅。",
            "career": "工作富有想象力，适合创意类工作。灵感丰富。",
            "wealth": "财运平稳，有艺术相关的财路。理财需理性。"
        }
    }

    LUCKY_ELEMENTS = {
        "白羊座": {"color": "红色", "number": 9, "direction": "东方"},
        "金牛座": {"color": "绿色", "number": 6, "direction": "东方"},
        "双子座": {"color": "黄色", "number": 5, "direction": "西方"},
        "巨蟹座": {"color": "银色", "number": 2, "direction": "北方"},
        "狮子座": {"color": "橙色", "number": 1, "direction": "南方"},
        "处女座": {"color": "灰色", "number": 5, "direction": "西方"},
        "天秤座": {"color": "粉色", "number": 6, "direction": "西方"},
        "天蝎座": {"color": "深红", "number": 0, "direction": "北方"},
        "射手座": {"color": "紫色", "number": 3, "direction": "南方"},
        "摩羯座": {"color": "黑色", "number": 8, "direction": "南方"},
        "水瓶座": {"color": "蓝色", "number": 4, "direction": "西方"},
        "双鱼座": {"color": "海蓝", "number": 7, "direction": "东南"}
    }

    # 每日箴言
    AFFIRMATIONS = {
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

    def __init__(self):
        self.today = datetime.now()

    async def get_fortune(self, sign: str) -> dict:
        """获取星座运势（带 AI 增强）"""
        sign = sign.strip()

        # 支持简称
        sign_map = {
            "白羊": "白羊座", "金牛": "金牛座", "双子": "双子座",
            "巨蟹": "巨蟹座", "狮子": "狮子座", "处女": "处女座",
            "天秤": "天秤座", "天蝎": "天蝎座", "射手": "射手座",
            "摩羯": "摩羯座", "水瓶": "水瓶座", "双鱼": "双鱼座"
        }
        sign = sign_map.get(sign, sign)

        if sign not in self.SIGNS:
            valid = list(self.SIGNS.keys())
            raise ValueError(f"无效的星座: {sign}，请输入: {', '.join(valid)}")

        # 基于日期生成随机数种子
        seed = hash(f"{sign}{self.today.strftime('%Y%m%d')}")
        random.seed(seed)

        sign_info = self.SIGNS[sign]
        date_str = self.today.strftime("%Y年%m月%d日")

        # 准备上下文
        context = {
            "sign": sign,
            "date": date_str,
            "date_range": sign_info["dates"],
            "element": sign_info["element"],
            "ruler": sign_info["ruler"]
        }

        # 调用 AI 生成运势
        ai_result = await ai_service.generate_constellation_fortune(context)

        if ai_result:
            # 使用 AI 结果
            return {
                "sign": sign,
                "date": date_str,
                "date_range": sign_info["dates"],
                "element": sign_info["element"],
                "ruler": sign_info["ruler"],
                "fortune_level": ai_result.get("fortune_level", self._get_random_levels()),
                "description": ai_result.get("description", self.FORTUNE_TEMPLATES[sign]),
                "ai_insight": ai_result.get("ai_insight", ""),
                "lucky": ai_result.get("lucky", self.LUCKY_ELEMENTS[sign]),
                "daily_affirmation": ai_result.get("daily_affirmation", self.AFFIRMATIONS.get(sign, ""))
            }
        else:
            # 降级到模板
            return {
                "sign": sign,
                "date": date_str,
                "date_range": sign_info["dates"],
                "element": sign_info["element"],
                "ruler": sign_info["ruler"],
                "fortune_level": self._get_random_levels(),
                "description": self.FORTUNE_TEMPLATES[sign],
                "ai_insight": f"{sign}的你，今天充满正能量，把握机遇！",
                "lucky": self.LUCKY_ELEMENTS[sign],
                "daily_affirmation": self.AFFIRMATIONS.get(sign, "相信自己，今天会是美好的一天。")
            }

    def _get_random_levels(self) -> dict:
        """获取随机运势等级"""
        return {
            "overall": random.choice(self.FORTUNE_LEVELS["overall"]),
            "love": random.choice(self.FORTUNE_LEVELS["love"]),
            "career": random.choice(self.FORTUNE_LEVELS["career"]),
            "wealth": random.choice(self.FORTUNE_LEVELS["wealth"])
        }
