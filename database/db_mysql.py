# -*- coding:utf-8 -*-
"""
@Time : 2025
@Author: 好好学习天天向上
@Des: mysql数据库
"""



from contextlib import asynccontextmanager

from fastapi import FastAPI
from tortoise.contrib.fastapi import RegisterTortoise   #  用于连接数据库
from tortoise import connections            #  用于关闭数据库
from config import settings                 #  配置信息


#  这里采用的是配置文件 config里的内容
MYSQL_HOST = settings.MYSQL_HOST            # 主机地址
MYSQL_PORT = settings.MYSQL_PORT            # 端口
MYSQL_USER = settings.MYSQL_USER            # 数据库用户名
MYSQL_PASSWORD = settings.MYSQL_PASSWORD    # 密码
MYSQL_DATABASE = settings.MYSQL_DATABASE    # 数据库名
MINSIZE = settings.MINSIZE                  # 最小连接数
MAXSIZE = settings.MAXSIZE                  # 最长连接数
CHARSET = settings.CHARSET                  # 字符集
ECHO = settings.ECHO                        # echo  布尔值  是否打印sql日志

TORTOISE_MODELS = ['models.base']

TORTOISE_ORM = {
    'connections': {
        'default': {
            # 'engine': 'tortoise.backends.asyncpg',  PostgreSQL
            'engine': 'tortoise.backends.mysql',  # 指定数据库引擎 MySQL or Mariadb
            'credentials': {                       # 数据库连接凭证
                'host': MYSQL_HOST,
                'port': MYSQL_PORT,
                'user': MYSQL_USER,
                'password': MYSQL_PASSWORD,
                'database': MYSQL_DATABASE,
                'minsize': settings.MINSIZE,
                'maxsize': settings.MAXSIZE,
                'charset': settings.CHARSET,
                "echo": settings.ECHO
            }
        },
    },
    'apps': {
        'models': {
            'models': TORTOISE_MODELS,
            'default_connection': 'default',        # 默认连接名

        }
    },
    'use_tz': False,                # 时区 若为True  则下面的亚洲上海时区不会生效
    'timezone': 'Asia/Shanghai'
}

#  采用的是异步上下文管理器
@asynccontextmanager
async def register_mysql(app: FastAPI):
    try:
        async with RegisterTortoise(
            app,                        # FastAPI实例
            config=TORTOISE_ORM,        # 配置信息
            generate_schemas=True,      # 若数据库中没有表结构则自动生成
            add_exception_handlers=True
        ):
            yield print("MySQL 数据库连接成功")        # yield 用于返回资源，并在 with 块结束时执行清理操作

            await connections.close_all()           #  原来的tortise.close_connection()已经弃用
            print("MySQL 数据库连接已经关闭")
    except Exception as e:
        print(e)

