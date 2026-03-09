"""星座运势路由"""
from fastapi import APIRouter, HTTPException
from services.constellation_service import ConstellationService

router = APIRouter()

@router.get("/constellation/{sign}")
async def get_constellation_fortune(sign: str):
    """获取星座运势（带 AI 分析）

    - sign: 星座名称 (白羊座/金牛座/双子座/巨蟹座/狮子座/处女座/天秤座/天蝎座/射手座/摩羯座/水瓶座/双鱼座)
    """
    try:
        service = ConstellationService()
        return await service.get_fortune(sign)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/constellation")
async def list_constellations():
    """获取所有星座列表"""
    return {
        "constellations": [
            {"name": "白羊座", "date_range": "3月21日-4月19日", "element": "火象"},
            {"name": "金牛座", "date_range": "4月20日-5月20日", "element": "土象"},
            {"name": "双子座", "date_range": "5月21日-6月21日", "element": "风象"},
            {"name": "巨蟹座", "date_range": "6月22日-7月22日", "element": "水象"},
            {"name": "狮子座", "date_range": "7月23日-8月22日", "element": "火象"},
            {"name": "处女座", "date_range": "8月23日-9月22日", "element": "土象"},
            {"name": "天秤座", "date_range": "9月23日-10月23日", "element": "风象"},
            {"name": "天蝎座", "date_range": "10月24日-11月22日", "element": "水象"},
            {"name": "射手座", "date_range": "11月23日-12月21日", "element": "火象"},
            {"name": "摩羯座", "date_range": "12月22日-1月19日", "element": "土象"},
            {"name": "水瓶座", "date_range": "1月20日-2月18日", "element": "风象"},
            {"name": "双鱼座", "date_range": "2月19日-3月20日", "element": "水象"}
        ]
    }
