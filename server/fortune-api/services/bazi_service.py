"""八字排盘服务"""
from typing import Optional, Dict, List
from datetime import datetime
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.ai_service import ai_service


class BaziService:
    TIANGAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
    DIZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]
    SHICHEN = {0:"子",1:"子",2:"丑",3:"丑",4:"寅",5:"寅",6:"卯",7:"卯",8:"辰",9:"辰",10:"巳",11:"巳",
               12:"午",13:"午",14:"未",15:"未",16:"申",17:"申",18:"酉",19:"酉",20:"戌",21:"戌",22:"亥",23:"亥"}
    TIANGAN_WUXING = {"甲":"木","乙":"木","丙":"火","丁":"火","戊":"土","己":"土","庚":"金","辛":"金","壬":"水","癸":"水"}
    DIZHI_WUXING = {"子":"水","丑":"土","寅":"木","卯":"木","辰":"土","巳":"火","午":"火","未":"土","申":"金","酉":"金","戌":"土","亥":"水"}
    SHENGXIAO = ["鼠","牛","虎","兔","龙","蛇","马","羊","猴","鸡","狗","猪"]

    def __init__(self):
        try:
            from lunar_python import Solar
            self.Solar = Solar
            self.has_lunar = True
        except:
            self.has_lunar = False

    async def calculate(self, year, month, day, hour, gender):
        """计算八字并生成 AI 分析"""
        # 获取基础八字数据
        if self.has_lunar:
            base_result = self._with_lunar(year, month, day, hour, gender)
        else:
            base_result = self._manual(year, month, day, hour, gender)

        # 调用 AI 生成深度分析
        context = {
            **base_result,
            "gender": gender
        }
        ai_analysis = await ai_service.generate_bazi_analysis(context)

        # 添加 AI 分析结果
        base_result["ai_analysis"] = ai_analysis

        return base_result

    def _with_lunar(self, year, month, day, hour, gender):
        from lunar_python import Solar
        solar = Solar.fromDate(datetime(year, month, day, hour if hour else 12))
        lunar = solar.getLunar()
        bazi = lunar.getEightChar()

        y_g, y_z = bazi.getYearGan(), bazi.getYearZhi()
        m_g, m_z = bazi.getMonthGan(), bazi.getMonthZhi()
        d_g, d_z = bazi.getDayGan(), bazi.getDayZhi()

        if hour is not None:
            h_g, h_z = bazi.getTimeGan(), bazi.getTimeZhi()
        else:
            h_g, h_z = "未知", "未知"

        wuxing = self._count_wuxing([y_g,m_g,d_g,h_g if h_g!="未知" else None], [y_z,m_z,d_z,h_z if h_z!="未知" else None])
        shengxiao = lunar.getYearShengXiao()
        xingzuo = self._xingzuo(month, day)

        return {
            "solar_date": f"{year}年{month}月{day}日",
            "lunar_date": f"{lunar.getYearInChinese()}年{lunar.getMonthInChinese()}月{lunar.getDayInChinese()}",
            "bazi": {
                "year": {"gan": y_g, "zhi": y_z},
                "month": {"gan": m_g, "zhi": m_z},
                "day": {"gan": d_g, "zhi": d_z},
                "hour": {"gan": h_g, "zhi": h_z}
            },
            "wuxing": wuxing,
            "nayin": [bazi.getYearNaYin(), bazi.getMonthNaYin(), bazi.getDayNaYin(), bazi.getTimeNaYin() if hour else "未知"],
            "xingzuo": xingzuo,
            "shengxiao": shengxiao,
            "detail": self._detail(d_g, wuxing, shengxiao, xingzuo, y_g, y_z, m_g, m_z, d_g, d_z, h_g, h_z)
        }

    def _manual(self, year, month, day, hour, gender):
        y_g = self.TIANGAN[(year-4)%10]
        y_z = self.DIZHI[(year-4)%12]
        m_g = self.TIANGAN[(year*12+month+1)%10]
        m_z = self.DIZHI[(month+1)%12]
        base = datetime(1900,1,31)
        days = (datetime(year,month,day)-base).days
        d_g = self.TIANGAN[days%10]
        d_z = self.DIZHI[days%12]

        if hour is not None:
            h_z = self.SHICHEN[hour]
            h_g = self.TIANGAN[(self.TIANGAN.index(d_g)*2 + self.DIZHI.index(h_z))%10]
        else:
            h_g, h_z = "未知", "未知"

        wuxing = self._count_wuxing([y_g,m_g,d_g], [y_z,m_z,d_z])
        shengxiao = self.SHENGXIAO[(year-4)%12]
        xingzuo = self._xingzuo(month, day)

        return {
            "solar_date": f"{year}年{month}月{day}日",
            "lunar_date": "需lunar_python库",
            "bazi": {"year":{"gan":y_g,"zhi":y_z},"month":{"gan":m_g,"zhi":m_z},"day":{"gan":d_g,"zhi":d_z},"hour":{"gan":h_g,"zhi":h_z}},
            "wuxing": wuxing,
            "nayin": ["需lunar_python库"],
            "xingzuo": xingzuo,
            "shengxiao": shengxiao,
            "detail": self._detail(d_g, wuxing, shengxiao, xingzuo, y_g, y_z, m_g, m_z, d_g, d_z, h_g, h_z)
        }

    def _count_wuxing(self, gans, zhis):
        w = {"金":0,"木":0,"水":0,"火":0,"土":0}
        for g in gans:
            if g and g in self.TIANGAN_WUXING: w[self.TIANGAN_WUXING[g]] += 1
        for z in zhis:
            if z and z in self.DIZHI_WUXING: w[self.DIZHI_WUXING[z]] += 1
        return w

    def _xingzuo(self, m, d):
        dates = [((1,20),(2,18),"水瓶座"),((2,19),(3,20),"双鱼座"),((3,21),(4,19),"白羊座"),
                 ((4,20),(5,20),"金牛座"),((5,21),(6,21),"双子座"),((6,22),(7,22),"巨蟹座"),
                 ((7,23),(8,22),"狮子座"),((8,23),(9,22),"处女座"),((9,23),(10,23),"天秤座"),
                 ((10,24),(11,22),"天蝎座"),((11,23),(12,21),"射手座"),((12,22),(12,31),"摩羯座"),((1,1),(1,19),"摩羯座")]
        for s,e,n in dates:
            if (m==s[0] and d>=s[1]) or (m==e[0] and d<=e[1]): return n
        return "摩羯座"

    def _detail(self, dg, wx, sx, xz, yg, yz, mg, mz, dg2, dz, hg, hz):
        dw = self.TIANGAN_WUXING.get(dg, "未知")
        return f"""【命主信息】
日主为{dg}，五行属{dw}，生肖属{sx}，星座为{xz}。

【八字分析】
年柱 {yg}{yz}：代表祖上和早年运势
月柱 {mg}{mz}：代表父母和青年运势
日柱 {dg2}{dz}：代表自身，日主属{dw}
时柱 {hg}{hz}：代表子女和晚年运势

【五行分析】
金{wx['金']}个、木{wx['木']}个、水{wx['水']}个、火{wx['火']}个、土{wx['土']}个

【性格特点】
{self._personality(dw)}"""

    def _personality(self, w):
        p = {"金":"刚毅果断，疏财仗义，深知廉耻。",
             "木":"博爱恻隐，质朴清高，仁慈温和。",
             "水":"深思熟虑，足智多谋，学识过人。",
             "火":"谦和恭敬，热情开朗，积极向上。",
             "土":"忠孝诚信，度量宽厚，稳重踏实。"}
        return p.get(w, "性格温和，待人和善。")
