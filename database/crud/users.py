from sqlalchemy.orm import Session
from sqlalchemy import select, outerjoin
from sqlalchemy import Integer
from ..models import User, MapNode
from typing import Optional, Dict, Any, List

# -------------------- 自定义异常 --------------------

class UserBizError(RuntimeError):
    """用户相关业务异常基类，调用方可直接 catch 它做统一反馈。"""
    pass


class MapNodeNotFoundError(UserBizError):
    pass


class UsernameExistsError(UserBizError):
    pass


class UserNotFoundError(UserBizError):
    pass


# -------------------- 用户相关接口 --------------------

def create_user(db: Session,
                username: str,
                password: str,
                map_node_id: int) -> User:
    """
    创建用户，authority 字段直接写入对应 MapNode 的 id。
    有任何业务异常都会抛出 UserBizError 子类，方便调用方捕获并反馈。
    """
    # 1. 校验 MapNode 是否存在
    map_node = db.get(MapNode, map_node_id)
    if map_node is None:
        raise MapNodeNotFoundError(f"MapNode(id={map_node_id}) 不存在")

    # 2. 校验用户名是否已存在
    if db.scalar(select(User).where(User.name == username)):
        raise UsernameExistsError(f"用户名 '{username}' 已存在")

    # 3. 创建并提交
    new_user = User(
        name=username,
        password=password,      # 明文存储，不加密
        authority=str(map_node.id)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return str(new_user.id)


def delete_user_by_id(db: Session, user_id: str) -> None:
    """
    根据用户 id 删除用户。
    若用户不存在，抛出 UserNotFoundError。
    """
    user = db.get(User, user_id)
    if user is None:
        raise UserNotFoundError(f"用户 id='{user_id}' 不存在")
    
    if user.authority == "1":
        raise UserBizError("无法删除超级管理员")
    
    db.delete(user)
    db.commit()


def get_password_by_id(db: Session, user_id: str) -> str:
    """
    根据用户 id 获取密码明文。
    若用户不存在，抛出 UserNotFoundError。
    """
    user = db.get(User, user_id)
    if user is None:
        raise UserNotFoundError(f"用户 id='{user_id}' 不存在")
    return user.password


def get_user_by_name(db: Session, username: str) -> Optional[User]:
    return db.scalar(select(User).where(User.name == username))


def list_all_users_with_mapname(db: Session) -> List[Dict[str, Any]]:
    """
    获取全部用户列表，包含用户id、用户名和对应的地图节点名称。
    返回格式: [{id:..., name:..., mapname:...}]
    其中mapname是根据User.authority(id)获取的MapNode名称。
    """
    # 修改关联条件：从 User.authority (path) == MapNode.path 改为 User.authority (id) == MapNode.id
    # 需要先将 User.authority 从字符串转换回整数进行关联
    stmt = (
        select(User.id, User.name, MapNode.name.label('mapname'))
        .select_from(outerjoin(User, MapNode, User.authority.cast(Integer) == MapNode.id))
    )
    result = db.execute(stmt).all()
    
    users_with_mapnames = []
    for row in result:
        users_with_mapnames.append({
            'id': str(row.id),      # 确保 id 是字符串格式
            'name': row.name,
            'mapname': row.mapname if row.mapname else None # 如果找不到对应的 MapNode，则 mapname 为 None
        })
        
    return users_with_mapnames
