import os

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers import news, users, favorite, history
from utils.exception_handlers import register_exception_handlers

load_dotenv()

app = FastAPI()

register_exception_handlers(app)  # 注册全局异常处理器

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "*").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,  # 由 CORS_ORIGINS 配置，多个地址用英文逗号分隔
    allow_credentials="*" not in cors_origins,  # 允许任意来源时不能同时允许凭证
    allow_methods=["*"],     # 允许所有方法
    allow_headers=["*"],     # 允许所有头部
)

@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/health")
async def health():
    """轻量健康检查：给 Docker HEALTHCHECK / Jenkins 探活用"""
    return {"status": "ok"}


app.include_router(news.router)
app.include_router(users.router)
app.include_router(favorite.router)
app.include_router(history.router)
