# -*- coding:utf-8 -*-
"""
@Time : 2025
@Author: 好好学习天天向上
@Des: 基本配置文件
"""

import os
from dotenv import load_dotenv, find_dotenv
from pydantic_settings import BaseSettings
from typing import List, ClassVar


class Config(BaseSettings):
    # 加载环境变量
    load_dotenv(find_dotenv(), override=True)
    # 调试模式
    APP_DEBUG: bool = True
    # 项目信息
    VERSION: str = "0.0.1"
    PROJECT_NAME: str = "fastapi-demo"
    DESCRIPTION: str = 'fastapi项目demo'
    # 静态资源目录
    STATIC_DIR: ClassVar[str] = os.path.join(os.getcwd(), "static")
    TEMPLATE_DIR: ClassVar[str] = os.path.join(STATIC_DIR, "templates")
    # 跨域请求
    CORS_ORIGINS: List = ["*"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: List = ["*"]
    CORS_ALLOW_HEADERS: List = ["*"]
    # Session
    SECRET_KEY: str = "session"
    SESSION_COOKIE: str = "session_id"
    SESSION_MAX_AGE: int = 14 * 24 * 60 * 60
    # Jwt
    JWT_SECRET_KEY: str = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 24 * 60
    #  数据库连接配置‘
    MYSQL_HOST: str = 'localhost'
    MYSQL_PORT: str = '3306'
    MYSQL_USER: str = 'root'
    MYSQL_PASSWORD: str = '123456'
    MYSQL_DATABASE: str = 'base'
    MINSIZE: int = 1
    MAXSIZE: int = 5
    CHARSET: str = 'utf8mb4'
    ECHO: bool = True

    SWAGGER_UI_OAUTH2_REDIRECT_URL: str = "/api/v1/test/oath2"


settings = Config()
