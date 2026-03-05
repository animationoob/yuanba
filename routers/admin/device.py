import json
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import select
from typing import Annotated

from database import get_db
from database.models import User, YuanbaDevice, DeviceLocalConfig
from database.crud.device import (
    add_leaf_node_with_wt,
    create_map_node,
    remove_fedevice,
    remove_map_node,
    add_leaf_node_with_tn,
    add_leaf_node_with_fe,
    remove_tndevice,
    remove_wtdevice,
    set_image_desc,
    add_leaf_node_with_yb,
    remove_ybdevice
)
from ..oauth import get_current_user

router = APIRouter(prefix="/admin_device", tags=["管理设备相关接口"])

# =================================== 请求体 ===================================
class SetImageDesc(BaseModel):
    image_id: str
    quantity: int
    box_coords: str


# --------------------------------------
# 统一响应格式
# --------------------------------------
def ok(data: dict | None = None) -> dict:
    return {"code": 0, "msg": "ok", "data": data or {}}


# 1. 添加地点节点
@router.post("/add_map_node")
async def add_map_node_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    name: str,
    coordi: str,
    par_node_id: int,
) -> dict:
    """添加地点节点，成功返回 200；任何异常抛 HTTPException"""
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限创建节点")

    try:
        node = create_map_node(db, name, par_node_id, coordi)
        return ok(
            {
                "id": node.id,
                "name": node.name,
                "coordi": json.loads(node.coordi),
                "level": node.level,
                "path": node.path,
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# 2. 删除地点节点
@router.post("/remove_map_node")
async def remove_map_node_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    map_node_id: int,
) -> dict:
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限删除节点")
    try:
        remove_map_node(db, map_node_id)          # 成功就无异常
        return ok()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# 3. 添加天牛设备节点（含安装信息）
@router.post("/add_leaf_node_with_tn")
async def add_leaf_node_with_tn_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    device_code: str,
    device_name: str,
    par_node_id: int,
    coordi: str,
    # 【安装信息参数】
    install_time: Optional[datetime] = None,
    installer: Optional[str] = None,
    install_location: Optional[str] = None,
    maintenance_date: Optional[datetime] = None,
) -> dict:
    """添加天牛设备节点"""
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限创建设备")

    try:
        leaf = add_leaf_node_with_tn(
            db, 
            device_code, 
            device_name, 
            par_node_id, 
            coordi,
            install_time=install_time,
            installer=installer,
            install_location=install_location,
            maintenance_date=maintenance_date
        )
        return ok(
            {
                "leaf_id": leaf.id,
                "device_id": leaf.device_id,
                "path": leaf.path,
                "from_device_table": leaf.from_device_table,
                "coordi": json.loads(leaf.coordi),
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# 4. 添加飞鹅设备节点（含安装信息）
@router.post("/add_leaf_node_with_fe")
async def add_leaf_node_with_fe_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    device_code: str,
    device_name: str,
    par_node_id: int,
    coordi: str,
    # 【安装信息参数】
    install_time: Optional[datetime] = None,
    installer: Optional[str] = None,
    install_location: Optional[str] = None,
    maintenance_date: Optional[datetime] = None,
) -> dict:
    """添加飞鹅设备节点"""
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限创建设备")

    try:
        leaf = add_leaf_node_with_fe(
            db, 
            device_code, 
            device_name, 
            par_node_id, 
            coordi,
            install_time=install_time,
            installer=installer,
            install_location=install_location,
            maintenance_date=maintenance_date
        )
        return ok(
            {
                "leaf_id": leaf.id,
                "device_id": leaf.device_id,
                "path": leaf.path,
                "from_device_table": leaf.from_device_table,
                "coordi": json.loads(leaf.coordi),
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# 5. 添加气象设备节点（含安装信息）
@router.post("/add_leaf_node_with_wt")
async def add_leaf_node_with_wt_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    device_code: str,
    device_name: str,
    par_node_id: int,
    coordi: str,
    # 【安装信息参数】
    install_time: Optional[datetime] = None,
    installer: Optional[str] = None,
    install_location: Optional[str] = None,
    maintenance_date: Optional[datetime] = None,
) -> dict:
    """添加气象设备节点"""
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限创建设备")

    try:
        leaf = add_leaf_node_with_wt(
            db, 
            device_code, 
            device_name, 
            par_node_id, 
            coordi,
            install_time=install_time,
            installer=installer,
            install_location=install_location,
            maintenance_date=maintenance_date
        )
        return ok(
            {
                "leaf_id": leaf.id,
                "device_id": leaf.device_id,
                "path": leaf.path,
                "from_device_table": leaf.from_device_table,
                "coordi": json.loads(leaf.coordi),
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# 6. 删除天牛设备节点
@router.post("/remove_tndevice")
async def remove_tndevice_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    tn_id: str,
) -> dict:
    """删除天牛设备节点"""
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限删除设备")
    
    try:
        remove_tndevice(db, tn_id)
        return ok()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    

# 7. 删除飞鹅设备节点
@router.post("/remove_fedevice")
async def remove_fedevice_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    fe_id: str,
) -> dict:
    """删除飞鹅设备节点"""
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限删除设备")
    
    try:
        remove_fedevice(db, fe_id)
        return ok()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# 8. 删除气象设备节点
@router.post("/remove_wtdevice")
async def remove_wtdevice_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    wt_id: str,
) -> dict:
    """删除气象设备节点"""
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限删除设备")
    
    try:
        remove_wtdevice(db, wt_id)
        return ok()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# 9. 添加/修改图片描述
@router.post("/set_image_desc")
async def set_image_desc_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    body: SetImageDesc,
) -> dict:
    """添加/修改图片描述"""
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限修改图片描述")
    
    try:
        set_image_desc(db, body.image_id, body.quantity, body.box_coords)
        return ok()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


# 10. 获取源霸设备列表（遍历同步表，显示可接入的设备）
@router.get("/get_yuanba_devices")
async def get_yuanba_devices_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict:
    """
    获取所有从源霸同步过来的设备列表（用于选择接入新平台）
    可选：排除已接入平台的设备（通过LEFT JOIN device_local_config）
    """
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限查看设备列表")
    
    try:
        # 查询所有源霸设备，并标记是否已接入平台
        # 通过LEFT JOIN device_local_config表，判断是否存在关联记录
        stmt = select(
            YuanbaDevice.device_code,
            YuanbaDevice.device_name,
            YuanbaDevice.status,
            DeviceLocalConfig.id.label("config_id")
        ).outerjoin(
            DeviceLocalConfig,
            YuanbaDevice.device_code == DeviceLocalConfig.device_code
        ).order_by(YuanbaDevice.device_name)
        
        results = db.execute(stmt).all()
        
        devices = []
        for row in results:
            devices.append({
                "device_code": row.device_code,
                "device_name": row.device_name,
                "status": row.status,
                "is_configured": row.config_id is not None  # True表示已接入平台
            })
        
        return ok({"devices": devices, "total": len(devices)})
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# 11. 添加测报灯设备节点（yb，含安装信息）
@router.post("/add_leaf_node_with_yb")
async def add_leaf_node_with_yb_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    device_code: str,
    custom_name: str,
    position: str,
    par_node_id: int,
    coordi: str,
    # 【安装信息参数】
    install_time: Optional[datetime] = None,
    installer: Optional[str] = None,
    install_location: Optional[str] = None,
    maintenance_date: Optional[datetime] = None,
) -> dict:
    """添加测报灯设备节点（将源霸设备接入新平台）"""
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限创建设备")
    
    try:
        yuanba_dev = db.execute(
            select(YuanbaDevice).filter(YuanbaDevice.device_code == device_code)
        ).scalar_one_or_none()
        
        if not yuanba_dev:
            raise ValueError(f"设备编码 {device_code} 不存在于源霸设备库")
        
        existing = db.execute(
            select(DeviceLocalConfig).filter(DeviceLocalConfig.device_code == device_code)
        ).scalar_one_or_none()
        
        if existing:
            raise ValueError(f"设备 {device_code} 已接入平台")
        
        # 把 position 和安装信息传给函数
        leaf = add_leaf_node_with_yb(
            db, 
            device_code=device_code,
            device_name=custom_name,
            position=position,
            par_node_id=par_node_id,
            coordi=coordi,
            install_time=install_time,
            installer=installer,
            install_location=install_location,
            maintenance_date=maintenance_date
        )
        
        return ok(
            {
                "leaf_id": str(leaf.id),
                "device_id": str(leaf.device_id),
                "device_code": device_code,
                "custom_name": custom_name,
                "position": position,
                "coordi": json.loads(leaf.coordi) if leaf.coordi else None,
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# 12. 删除测报灯设备节点
@router.post("/remove_ybdevice")
async def remove_ybdevice_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    yb_id: str,
) -> dict:
    """删除测报灯设备节点（从平台移除，但保留yuanba_devices原始数据）"""
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限删除设备")
    
    try:
        remove_ybdevice(db, yb_id)
        return ok({"message": "设备已从平台移除"})
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# 【可选】查询设备安装信息
@router.get("/get_device_installation_info")
async def get_device_installation_info_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    device_code: str,
) -> dict:
    """获取设备的安装信息"""
    try:
        from database.crud.device import get_device_installation_info
        info = get_device_installation_info(db, device_code)
        
        if not info:
            return ok({"data": None})
        
        return ok({
            "data": {
                "install_time": info.get("install_time").isoformat() if info.get("install_time") else None,
                "installer": info.get("installer"),
                "install_location": info.get("install_location"),
                "maintenance_date": info.get("maintenance_date").isoformat() if info.get("maintenance_date") else None,
                "remark": info.get("remark"),
            }
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# 【可选】更新设备安装信息
@router.post("/update_device_installation_info")
async def update_device_installation_info_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    device_code: str,
    install_time: Optional[datetime] = None,
    installer: Optional[str] = None,
    install_location: Optional[str] = None,
    maintenance_date: Optional[datetime] = None,
    remark: Optional[str] = None,
) -> dict:
    """修改设备的安装信息"""
    if current_user.authority != "1":
        raise HTTPException(status_code=403, detail="无权限修改")
    
    try:
        from database.crud.device import update_device_installation_info
        update_device_installation_info(
            db, 
            device_code=device_code,
            install_time=install_time,
            installer=installer,
            install_location=install_location,
            maintenance_date=maintenance_date,
            remark=remark
        )
        return ok({"message": "安装信息更新成功"})
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")