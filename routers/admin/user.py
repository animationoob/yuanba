from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Annotated
from pydantic import BaseModel 
from sqlalchemy import select

from database import get_db          
from database.crud.users import create_user, list_all_users_with_mapname, delete_user_by_id, UserNotFoundError, UserBizError
from database.models import MapNode, User
from ..oauth import  get_current_user, get_password_hash   

router = APIRouter(prefix="/admin_user", tags=["管理用户接口"])

# ==================  超级管理员创建用户  ==================

class CreateUserIn(BaseModel):
    username: str
    password: str
    map_node_id: int

class CreateUserOut(BaseModel):
    success: bool
    id: str | None = None
    msg: str | None = None

# =============================== 业务接口 ==============================

@router.post("/users", status_code=201, response_model=CreateUserOut)
async def create_user_by_admin(
    body: CreateUserIn,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]   # 先验 JWT
):
    # 1. 权限校验
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限创建用户")

    try:
        user_id = create_user(db, body.username, get_password_hash(body.password), body.map_node_id)
        return CreateUserOut(success=True, id=user_id)
    except Exception as e:
        # 其它内部异常 500
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


@router.get("/users_list")
async def users_list(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    # 1. 权限校验
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限获取用户列表")
    try:
        return list_all_users_with_mapname(db)
    except Exception as e:
        # 其它内部异常 500
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    

@router.delete("/users/{user_id}")
async def delete_user_endpoint(
    user_id: str,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """
    删除指定用户（超级管理员权限）
    保护规则：无法删除 authority="1" 的超级管理员
    """
    # 1. 权限校验
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限删除用户")
    
    # 2. 执行删除
    try:
        delete_user_by_id(db, user_id)
        return {"code": 0, "msg": "用户删除成功"}
    except UserNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except UserBizError as e:
        # 捕获"无法删除超级管理员"等业务错误
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")