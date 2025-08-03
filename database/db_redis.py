# -*- coding:utf-8 -*-
"""
@Time : 2025
@Author: 好好学习天天向上
@Des: redis数据库
"""



import os
from contextlib import asynccontextmanager
from redis.asyncio import Redis, ConnectionPool
from redis.exceptions import ConnectionError, TimeoutError

# Redis 连接池配置
sys_cache_pool = ConnectionPool(
    host=os.getenv('CACHE_HOST', '127.0.0.1'),
    port=int(os.getenv('CACHE_PORT', 6379)),
    db=int(os.getenv('CACHE_DB', 0)),
    decode_responses=True,
    encoding='utf-8',
)

code_cache_pool = ConnectionPool(

    host=os.getenv('CACHE_HOST', '127.0.0.1'),
    port=int(os.getenv('CACHE_PORT', 6379)),
    db=int(os.getenv('CACHE_DB', 1)),
    decode_responses=True,
    encoding='utf-8',
)

@asynccontextmanager
async def sys_cache():
    """
    系统缓存 Redis 数据库 0 的异步上下文管理器
    """
    redis_client = None
    try:
        redis_client = Redis(connection_pool=sys_cache_pool)
        if await redis_client.ping():  # 测试连接是否成功
            print("Redis数据库 0 连接成功")
        yield redis_client  # 返回 Redis 客户端
    except ConnectionError:
        print('Redis 0 连接错误')
    except TimeoutError:
        print('Redis 0 连接超时')
    except Exception as e:
        print(f'Redis 0 连接异常: {e}')
    finally:
        if redis_client:
            await redis_client.close()  # 关闭连接
            print("Redis数据库 0 连接已关闭")

@asynccontextmanager
async def code_cache():
    """
    系统缓存 Redis 数据库 1 的异步上下文管理器
    """
    redis_client = None
    try:
        redis_client = Redis(connection_pool=code_cache_pool)
        if await redis_client.ping():  # 测试连接是否成功
            print("Redis数据库 1 连接成功")
        yield redis_client  # 返回 Redis 客户端
    except ConnectionError:
        print('Redis 1 连接错误')
    except TimeoutError:
        print('Redis 1 连接超时')
    except Exception as e:
        print(f'Redis 1 连接异常: {e}')
    finally:
        if redis_client:
            await redis_client.close()  # 关闭连接
            print("Redis数据库 1 连接已关闭")

