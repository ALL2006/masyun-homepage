"""
命理测算 API 服务
提供八字排盘、生肖运势、星座运势功能
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import bazi, zodiac, constellation, digital_human

app = FastAPI(
    title="命理测算 API",
    description="提供八字排盘、生肖运势、星座运势功能",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(bazi.router, prefix="/api/fortune", tags=["八字排盘"])
app.include_router(zodiac.router, prefix="/api/fortune", tags=["生肖运势"])
app.include_router(constellation.router, prefix="/api/fortune", tags=["星座运势"])
app.include_router(digital_human.router, prefix="/api/digital-human", tags=["数字人"])


@app.get("/")
async def root():
    return {"message": "命理测算 API 服务运行中", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9000)
