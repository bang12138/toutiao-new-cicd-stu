from fastapi import FastAPI
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette.exceptions import HTTPException

from utils.exception import (
    general_exception_handler,
    http_exception_handler,
    integrity_error_handler,
    sqlalchemy_error_handler,
)


def register_exception_handlers(app: FastAPI) -> None:
    """注册全局异常处理器"""
    # 业务 HTTPException（用 Starlette 基类，可同时覆盖 404/405 等）
    app.add_exception_handler(HTTPException, http_exception_handler)
    # 数据库完整性约束错误
    app.add_exception_handler(IntegrityError, integrity_error_handler)
    # 其他数据库错误
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
    # 兜底：所有未处理的异常
    app.add_exception_handler(Exception, general_exception_handler)