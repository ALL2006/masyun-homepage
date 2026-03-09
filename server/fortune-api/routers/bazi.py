"""八字排盘路由"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from services.bazi_service import BaziService

router = APIRouter()

class BaziRequest(BaseModel):
    year: int
    month: int
    day: int
    hour: Optional[int] = None
    gender: str = "male"

@router.post("/bazi")
async def calculate_bazi(request: BaziRequest):
    """八字排盘（带 AI 深度分析）"""
    try:
        service = BaziService()
        return await service.calculate(
            year=request.year, month=request.month, day=request.day,
            hour=request.hour, gender=request.gender
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
