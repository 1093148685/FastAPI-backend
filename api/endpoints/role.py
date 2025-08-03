# -*- coding:utf-8 -*-
"""
@Time : 2025
@Author: 好好学习天天向上
@Des: 角色管理
"""
from typing import List
from fastapi import Query, APIRouter, Security
from core.Auth import check_permissions
from core.Response import res_antd, success, fail
from schemas.role import CreateRole, UpdateRole, RoleList
from models.base import Role
from tortoise.expressions import RawSQL  #  新添加修改  原始是from tortoise.queryset import F

'''
这部分导入了创建API路由、安全性和数据库查询所需的模块和函数。
RawSQL 用于执行原始SQL查询。
check_permissions 用于权限检查。
res_antd, success, fail 用于生成统一的响应格式。
CreateRole, UpdateRole, RoleList 是定义的schema模块。
Role 是数据库模型。
'''

# API路由初始化
# 初始化了一个FastAPI的APIRouter，用于处理所有以/role开头的请求。
router = APIRouter(prefix='/role')


# 所有角色下拉选项
@router.get("/all", summary="所有角色下拉选项专用", dependencies=[Security(check_permissions, scopes=["user_role"])])
async def all_roles_options(user_id: int = Query(None)):
    # 查询启用的角色
    roles = await Role.annotate(label=RawSQL("role_name"), value=RawSQL('id')).filter(role_status=True).values('label', "value")
    user_roles = []
    if user_id:
        # 当前用户角色
        user_role = await Role.filter(user__id=user_id, role_status=True).values_list('id')
        user_roles = [i[0] for i in user_role]
    data = {
        "all_role": roles,
        "user_roles": user_roles
    }
    return success(msg="所有角色下拉选项专用", data=data)

'''
这个路由处理GET请求，用于获取所有启用的角色，供下拉选项使用。
使用了依赖注入 check_permissions 来确保请求者有查看角色的权限。
函数内部首先获取所有启用的角色，然后如果提供了用户ID，则还会获取该用户的角色。
'''

#  创建角色
@router.post("", summary="角色添加", dependencies=[Security(check_permissions, scopes=["role_add"])])
async def create_role(post: CreateRole):
    """
    创建角色
    :param post: CreateRole
    :return:
    """
    result = await Role.create(**post.dict())
    if not result:
        return fail(msg="创建失败!")
    return success(msg="创建成功!")

'''
这个路由处理POST请求，用于创建新的角色。
使用了依赖注入 check_permissions 来确保请求者有添加角色的权限。
函数内部创建新的角色并返回成功或失败的消息
'''

@router.delete("", summary="角色删除", dependencies=[Security(check_permissions, scopes=["role_delete"])])
async def delete_role(role_id: int):
    """
    删除角色
    :param role_id:
    :return:
    """
    role = await Role.get_or_none(pk=role_id)
    if not role:
        return fail(msg="角色不存在!")
    result = await Role.filter(pk=role_id).delete()
    if not result:
        return fail(msg="删除失败!")
    return success(msg="删除成功!")


@router.put("", summary="角色修改", dependencies=[Security(check_permissions, scopes=["role_update"])])
async def update_role(post: UpdateRole):
    """
    更新角色
    :param post:
    :return:
    """
    data = post.dict()
    data.pop("id")
    result = await Role.filter(pk=post.id).update(**data)
    if not result:
        return fail(msg="更新失败!")
    return success(msg="更新成功!")


@router.get('', summary="角色列表", response_model=RoleList,
            dependencies=[Security(check_permissions, scopes=["role_query"])])
async def get_all_role(
        pageSize: int = 10,
        current: int = 1,
        role_name: str = Query(None),
        role_status: bool = Query(None),
        create_time: List[str] = Query(None)

) -> RoleList:
    """
    角色列表
    :param role_status:
    :param pageSize:
    :param current:
    :param role_name:
    :param create_time:
    :return:
    """
    query = {}
    if role_name:
        query.setdefault('role_name', role_name)
    if role_status is not None:
        query.setdefault('role_status', role_status)
    if create_time:
        query.setdefault('create_time__range', create_time)

    role = Role.annotate(key=RawSQL("id")).filter(**query).all()
    # 总数
    total = await role.count()
    # 查询
    data = await role.limit(pageSize).offset(pageSize * (current - 1)).order_by("-create_time") \
        .values(
        "key", "id", "role_name", "role_status", "role_desc", "create_time", "update_time")
    return res_antd(code=True, data=data, total=total)
