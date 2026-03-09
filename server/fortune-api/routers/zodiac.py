"""生肖运势路由"""
from fastapi import APIRouter, HTTPException
from services.zodiac_service import ZodiacService

router = APIRouter()

@router.get("/zodiac/{zodiac_name}")
async def get_zodiac_fortune(zodiac_name: str):
    """获取生肖运势（带 AI 分析）

    - zodiac_name: 生肖名称 (鼠/牛/虎/兔/龙/蛇/马/羊/猴/鸡/狗/猪)
    """
    try:
        service = ZodiacService()
        return await service.get_fortune(zodiac_name)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/zodiac")
async def list_zodiacs():
    """获取所有生肖列表"""
    return {
        "zodiacs": ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]
    }
