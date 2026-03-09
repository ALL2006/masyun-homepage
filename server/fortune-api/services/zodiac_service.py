"""生肖运势服务"""
import random
from datetime import datetime
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.ai_service import ai_service


class ZodiacService:
    ZODIACS = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]

    # 运势等级描述
    FORTUNE_LEVELS = {
        "overall": ["平稳发展", "稳中有升", "运势良好", "运势旺盛", "大吉大利"],
        "love": ["平平淡淡", "暗送秋波", "桃花初现", "桃花朵朵开", "良缘天定"],
        "career": ["按部就班", "小有进展", "稳步前进", "事业腾飞", "鸿运当头"],
        "wealth": ["量入为出", "小有收获", "财路渐开", "财源广进", "财源滚滚"]
    }

    # 基于日期的运势描述库（降级时使用）
    FORTUNE_TEMPLATES = {
        "鼠": {
            "overall": ["今日运势平稳，宜稳中求进。", "贵人运旺盛，有机会得到他人帮助。", "思维敏捷，适合处理复杂问题。"],
            "love": ["感情运势良好，单身者有机会遇到心仪对象。", "与伴侣相处融洽，感情升温。", "宜多与异性交流，扩展社交圈。"],
            "career": ["工作效率高，适合处理重要事务。", "有升职加薪的机会，把握机遇。", "与同事合作愉快，项目进展顺利。"],
            "wealth": ["财运平稳，不宜大额投资。", "有意外之财入账。", "理财需谨慎，避免冲动消费。"]
        },
        "牛": {
            "overall": ["今日踏实稳重，宜专注当下。", "耐心等待，好运将至。", "勤劳付出必有回报。"],
            "love": ["感情稳定，珍惜眼前人。", "单身者宜主动出击。", "与伴侣沟通顺畅，感情加深。"],
            "career": ["工作认真负责，受到领导赏识。", "适合开展新项目。", "与团队合作默契。"],
            "wealth": ["财运稳健，适合储蓄。", "有贵人相助，财路广开。", "投资宜保守。"]
        },
        "虎": {
            "overall": ["今日精力充沛，宜积极进取。", "勇气可嘉，敢于挑战。", "运势旺盛，把握机会。"],
            "love": ["热情似火，感情甜蜜。", "单身者魅力四射，桃花旺盛。", "与伴侣相处和谐。"],
            "career": ["事业运势强劲，有突破机会。", "领导能力展现，获团队认可。", "适合表达自我，争取资源。"],
            "wealth": ["财运亨通，有意外收获。", "投资眼光独到。", "收入增加，生活富足。"]
        },
        "兔": {
            "overall": ["今日温和待人，人缘极佳。", "运势平顺，心态平和。", "适合社交活动。"],
            "love": ["感情细腻，温柔体贴。", "单身者有浪漫邂逅。", "与伴侣感情融洽。"],
            "career": ["工作细致，成果出色。", "人际关系良好，得贵人相助。", "适合艺术创意类工作。"],
            "wealth": ["财运平稳，收入稳定。", "有偏财运势。", "理财有道，开源节流。"]
        },
        "龙": {
            "overall": ["今日气势如虹，诸事顺遂。", "贵人运旺，机遇不断。", "自信心强，容易成功。"],
            "love": ["魅力四射，异性缘佳。", "感情热烈，甜蜜幸福。", "单身者有望脱单。"],
            "career": ["事业腾飞，大展宏图。", "领导力强，团队信服。", "有升职加薪的可能。"],
            "wealth": ["财运旺盛，财源广进。", "投资顺利，收益可观。", "适合开拓新财路。"]
        },
        "蛇": {
            "overall": ["今日智慧过人，洞察力强。", "运势稳中有升。", "适合深思熟虑的事务。"],
            "love": ["感情专一，深情款款。", "单身者有神秘邂逅。", "与伴侣心有灵犀。"],
            "career": ["工作有条不紊，效率高。", "直觉敏锐，决策准确。", "适合研究分析类工作。"],
            "wealth": ["财运平稳，理财有方。", "有隐藏的赚钱机会。", "投资需谨慎分析。"]
        },
        "马": {
            "overall": ["今日活力四射，行动力强。", "适合外出活动。", "人脉广阔，社交活跃。"],
            "love": ["热情奔放，感情浓烈。", "单身者桃花运旺。", "与伴侣相处愉快。"],
            "career": ["事业发展迅速，机会多。", "适合出差或拓展业务。", "业绩突出，收入增加。"],
            "wealth": ["财运活跃，收入可观。", "有意外之财。", "消费需节制。"]
        },
        "羊": {
            "overall": ["今日温和善良，人缘好。", "适合艺术创作。", "心态平和，诸事顺心。"],
            "love": ["感情温柔细腻。", "单身者有温柔邂逅。", "与伴侣感情升温。"],
            "career": ["工作认真，有创意。", "团队合作顺利。", "有贵人提携。"],
            "wealth": ["财运平稳，积蓄增加。", "有艺术相关的财运。", "理财稳健。"]
        },
        "猴": {
            "overall": ["今日机智灵活，应变力强。", "贵人运旺，机会多。", "适合社交和谈判。"],
            "love": ["幽默风趣，异性缘佳。", "感情新鲜有趣。", "单身者有惊喜。"],
            "career": ["工作灵活，效率高。", "有创新突破。", "升职机会来临。"],
            "wealth": ["财运亨通，有横财。", "投资眼光准。", "收入多元化。"]
        },
        "鸡": {
            "overall": ["今日精明能干，做事有条理。", "注重细节，成果出色。", "适合整理规划类事务。"],
            "love": ["感情认真负责。", "单身者有稳定的缘分。", "与伴侣相处和谐。"],
            "career": ["工作勤奋，成绩斐然。", "有展示才华的机会。", "领导赏识，前途光明。"],
            "wealth": ["财运稳健，收入稳定。", "理财有道，积少成多。", "适合稳健投资。"]
        },
        "狗": {
            "overall": ["今日忠诚可靠，得人信任。", "运势平稳，贵人相助。", "适合团队合作。"],
            "love": ["感情专一忠诚。", "单身者有真诚的缘分。", "与伴侣互相信任。"],
            "career": ["工作尽责，获认可。", "有升职机会。", "团队贡献突出。"],
            "wealth": ["财运平稳，收入稳定。", "有贵人带财。", "适合稳健理财。"]
        },
        "猪": {
            "overall": ["今日福气满满，诸事顺遂。", "心态乐观，好运连连。", "适合享受生活。"],
            "love": ["感情甜蜜幸福。", "单身者有好运降临。", "与伴侣相处融洽。"],
            "career": ["工作顺利，成绩显著。", "有贵人相助。", "适合稳健发展。"],
            "wealth": ["财运旺盛，收入增加。", "有意外惊喜。", "理财顺利。"]
        }
    }

    # 幸运元素
    LUCKY_ELEMENTS = {
        "鼠": {"color": "蓝色", "number": 2, "direction": "北方"},
        "牛": {"color": "黄色", "number": 5, "direction": "中央"},
        "虎": {"color": "绿色", "number": 3, "direction": "东方"},
        "兔": {"color": "粉色", "number": 4, "direction": "东方"},
        "龙": {"color": "金色", "number": 6, "direction": "中央"},
        "蛇": {"color": "紫色", "number": 7, "direction": "南方"},
        "马": {"color": "红色", "number": 9, "direction": "南方"},
        "羊": {"color": "米色", "number": 8, "direction": "西南"},
        "猴": {"color": "白色", "number": 7, "direction": "西方"},
        "鸡": {"color": "银色", "number": 6, "direction": "西方"},
        "狗": {"color": "棕色", "number": 9, "direction": "西北"},
        "猪": {"color": "黑色", "number": 1, "direction": "北方"}
    }

    def __init__(self):
        self.today = datetime.now()

    async def get_fortune(self, zodiac_name: str) -> dict:
        """获取生肖运势（带 AI 增强）"""
        # 标准化输入
        zodiac_name = zodiac_name.strip()
        if zodiac_name not in self.ZODIACS:
            raise ValueError(f"无效的生肖: {zodiac_name}，请输入: {', '.join(self.ZODIACS)}")

        # 基于日期生成随机数种子，确保同一天同一生肖运势一致
        seed = hash(f"{zodiac_name}{self.today.strftime('%Y%m%d')}")
        random.seed(seed)

        date_str = self.today.strftime("%Y年%m月%d日")
        lucky = self.LUCKY_ELEMENTS[zodiac_name]

        # 准备上下文
        context = {
            "zodiac": zodiac_name,
            "date": date_str,
            "lucky": lucky
        }

        # 调用 AI 生成运势
        ai_result = await ai_service.generate_zodiac_fortune(context)

        if ai_result:
            # 使用 AI 结果
            return {
                "zodiac": zodiac_name,
                "date": date_str,
                "fortune_level": ai_result.get("fortune_level", self._get_random_levels()),
                "description": ai_result.get("description", self._get_random_descriptions(zodiac_name)),
                "ai_insight": ai_result.get("ai_insight", ""),
                "lucky": ai_result.get("lucky", lucky),
                "tips": ai_result.get("tips", self._generate_tips(zodiac_name))
            }
        else:
            # 降级到模板
            return {
                "zodiac": zodiac_name,
                "date": date_str,
                "fortune_level": self._get_random_levels(),
                "description": self._get_random_descriptions(zodiac_name),
                "ai_insight": f"{zodiac_name}生肖的你，今天保持积极心态，好运自然来！",
                "lucky": lucky,
                "tips": self._generate_tips(zodiac_name)
            }

    def _get_random_levels(self) -> dict:
        """获取随机运势等级"""
        return {
            "overall": random.choice(self.FORTUNE_LEVELS["overall"]),
            "love": random.choice(self.FORTUNE_LEVELS["love"]),
            "career": random.choice(self.FORTUNE_LEVELS["career"]),
            "wealth": random.choice(self.FORTUNE_LEVELS["wealth"])
        }

    def _get_random_descriptions(self, zodiac: str) -> dict:
        """获取随机运势描述"""
        templates = self.FORTUNE_TEMPLATES[zodiac]
        return {
            "overall": random.choice(templates["overall"]),
            "love": random.choice(templates["love"]),
            "career": random.choice(templates["career"]),
            "wealth": random.choice(templates["wealth"])
        }

    def _generate_tips(self, zodiac: str) -> list:
        """生成小贴士"""
        tips = []
        lucky = self.LUCKY_ELEMENTS[zodiac]

        tips.append(f"今日幸运色：{lucky['color']}")
        tips.append(f"幸运数字：{lucky['number']}")
        tips.append(f"有利方位：{lucky['direction']}")
        tips.append("保持积极心态，好运自然来")

        return tips
