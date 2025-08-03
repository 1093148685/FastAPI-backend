# -*- coding:utf-8 -*-
"""
@Time : 2025
@Author: 好好学习天天向上
@Des: 权限管理
"""
from fastapi import APIRouter, Security
from tortoise.expressions import RawSQL  #  新添加修改  原始是from tortoise.queryset import F
from core.Auth import check_permissions
from core.Response import fail, success
from schemas import role, base
from models.base import Role, Access

'''
RawSQL 用于执行原始SQL查询。
check_permissions 用于权限检查。
fail 和 success 用于生成统一的响应格式。
role 和 base 是定义的schema模块。
Role 和 Access 是数据库模型。
'''

# 初始化了一个FastAPI的APIRouter，用于处理所有以/access开头的请求。
router = APIRouter(prefix='/access')

# 创建权限
@router.post('', summary="权限创建", response_model=base.BaseResp)
async def create_access(post: role.CreateAccess):
    """
    创建权限
    :param post: CreateAccess
    :return:
    """
    # 超级管理员可以创建权限
    # if req.state.user_id is not 1 and req.state.user_type is not False:
    #     return fail(msg="无法建权限!")

    check = await Access.get_or_none(scopes=post.scopes)
    if check:
        return fail(msg=f"scopes:{post.scopes} 已经存在!")
    result = await Access.create(**post.dict())
    if not result:
        return fail(msg="创建成功!")
    return success(msg=f"权限 {result.pk} 创建成功!")

'''
这个路由处理POST请求，用于创建新的权限。
post 参数是一个 CreateAccess 类型的schema，包含了创建权限所需的数据。
函数内部首先检查是否已经存在相同范围的权限，如果存在则返回错误。
如果不存在，则创建新的权限并返回成功消息
'''

# 获取全部权限
@router.get('', summary="权限查询", dependencies=[Security(check_permissions, scopes=["role_access"])])
async def get_all_access(role_id: int):
    """
    获取全部权限
    :return:
    """
    result = await Access.annotate(key=RawSQL('id'), title=RawSQL('access_name')).all() \
        .values("key", "title", "parent_id")
    # 当前角色权限
    role_access = await Access.filter(role__id=role_id).values_list('id')

    # 系统权限
    tree_data = access_tree(result, 0)
    # 角色权限
    role_access = [i[0] for i in role_access]
    data = {
        "all_access": tree_data,
        "role_access": role_access
    }
    return success(msg="当前用户可以下发的权限", data=data)

'''
这个路由处理GET请求，用于获取所有权限。
使用了依赖注入 check_permissions 来确保请求者有查看权限的权限。
函数内部首先获取所有权限，并构建权限树。
然后获取指定角色的权限，并返回所有权限和角色权限
'''

# 设置角色权限
@router.put('', summary="权限设置",
            dependencies=[Security(check_permissions, scopes=["role_access"])], response_model=base.BaseResp)
async def set_role_access(post: role.SetAccess):
    """
    设置角色权限
    :param post:
    :return:
    """
    # 获取当前角色
    role_data = await Role.get_or_none(id=post.role_id)
    # 清空权限
    await role_data.access.clear()
    # 无设置权限
    if not post.access:
        return success(msg="已清空当前角色所有权限!")
    # 获取分配的权限集合
    access = await Access.filter(id__in=post.access, is_check=True).all()
    # 添加权限
    await role_data.access.add(*access)
    return success(msg="保存成功!")


'''
这个路由处理PUT请求，用于设置角色的权限。
同样使用了 check_permissions 依赖来确保请求者有设置权限的权限。
函数内部首先获取角色数据，然后清除该角色的所有权限。
如果请求中包含了新的权限，则将这些权限添加到角色中。
'''

# 遍历权限树
def access_tree(data, pid):
    """
    遍历权限树
    :param data: rule[]
    :param pid: 父ID
    :return: list
    """
    result = []
    for item in data:
        if pid == item["parent_id"]:
            temp = access_tree(data, item["key"])
            if len(temp) > 0:
                # item["key"] = str(item["key"])
                item["children"] = temp
            result.append(item)
    return result
'''
这是一个辅助函数，用于构建权限树。
它递归地遍历权限数据，并根据父ID构建树形结构
'''