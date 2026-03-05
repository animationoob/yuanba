from datetime import datetime,timedelta
from fastapi import APIRouter, Depends, HTTPException,Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from typing import Annotated, Any, Dict, List,Optional
from sqlalchemy import and_, delete, select, func, distinct
from database import get_db          
from database.models import User, DeviceLocalConfig, YuanbaDevice,MapNode, LeafNode
from database.crud.device import (
    get_fedata_by_id, get_fedata_by_list, get_fehour_data, 
    get_feimages_by_id, get_map_devices, get_map_tree, 
    get_tndata_by_id, get_tndata_by_list, get_tnimages_by_id, 
    get_wtdata_by_list, get_wtsdata_by_id,get_ybimages_by_id,
     get_yb_label_stats_by_device, get_yb_label_stats_summary, get_yb_label_trend,
       get_fe_label_stats_by_device, get_fe_label_stats_summary, get_tn_label_stats_by_device,
       compare_devices_by_label, get_all_labels_by_device,get_tn_label_stats_summary,get_tn_label_trend
)
from ..oauth import get_current_user

router = APIRouter(prefix="/general_device", tags=["通用设备相关接口"])

# =========================== 请求参数 ==================================

class XxDataRequest(BaseModel):
    xx_id: str
    start_time: datetime = Field(..., example="2025-01-19T00:00:00")
    end_time: datetime   = Field(..., example="2025-01-19T23:59:59")

class ImagesQuery(BaseModel):
    xx_id: str
    page_size: int = Field(10, ge=1, le=200, description="每页条数")
    page_no: int = Field(1, ge=1, description="页码，从 1 开始")

class YbDeviceListRequest(BaseModel):
    """源霸设备列表查询请求"""
    yb_id_list: List[str] = Field(..., description="源霸设备ID列表")
    
class LabelStatsRequest(BaseModel):
    """标签统计基础请求"""
    device_code: str = Field(..., description="设备编号")
    start_time: Optional[datetime] = Field(None, example="2025-01-01T00:00:00", description="开始时间（可选，默认7天前）")
    end_time: Optional[datetime] = Field(None, example="2025-01-19T23:59:59", description="结束时间（可选，默认当前时间）")

class LabelSummaryRequest(BaseModel):
    """标签汇总请求"""
    device_code: str = Field(..., description="设备编号")
    days: int = Field(7, ge=1, le=365, description="查询天数，默认7天")

class LabelTrendRequest(BaseModel):
    """单标签趋势请求"""
    device_code: str = Field(..., description="设备编号")
    class_name: str = Field(..., description="标签/类别名称，如 moth, larva 等")
    days: int = Field(30, ge=1, le=365, description="查询天数，默认30天")

class DeviceCompareRequest(BaseModel):
    """多设备对比请求"""
    device_codes: List[str] = Field(..., description="设备编号列表", min_length=1)
    label: str = Field(..., description="要比对的标签名称")
    days: int = Field(7, ge=1, le=365, description="查询天数，默认7天")

# =========================== 相关业务 ==================================

@router.get("/devices_list_tree")
async def devices_list_tree(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
) -> dict:
    """
    获取当前用户权限范围内的设备树，成功必回 200。
    任何异常抛 HTTPException，FastAPI 会自动回 4xx/5xx。
    """
    try:
        return get_map_devices(db, int(current_user.authority))
    except ValueError as e:
        # 参数不合法 400
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        # 其它内部异常 500
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    

@router.get("/map_tree")
async def map_tree(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict:
    """
    获取地点树，成功必回 200。
    任何异常抛 HTTPException，FastAPI 会自动回 4xx/5xx。
    """
    try:
        return get_map_tree(db, int(current_user.authority))
    except Exception as e:
        # 其它内部异常 500
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


@router.post("/get_tndata_by_list")
async def xget_tndata_by_list(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    leaf_node_id_list: list[str],
) -> List[dict]:
    """
    获取多个传感器数据，成功必回 200。
    任何异常抛 HTTPException，FastAPI 会自动回 4xx/5xx。
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    try:
        return get_tndata_by_list(db, leaf_node_id_list)
    except Exception as e:
        # 其它内部异常 500
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    

@router.post("/get_fedata_by_list")
async def xget_fedata_by_list(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    leaf_node_id_list: list[str],
) -> List[dict]:
    """
    获取多个传感器数据，成功必回 200。
    任何异常抛 HTTPException，FastAPI 会自动回 4xx/5xx。
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    try:
        return get_fedata_by_list(db, leaf_node_id_list)
    except Exception as e:
        # 其它内部异常 500
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    

@router.post("/get_wtdata_by_list")
async def xget_fedata_by_list(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    leaf_node_id_list: list[str],
) -> List[dict]:
    """
    获取多个传感器数据，成功必回 200。
    任何异常抛 HTTPException，FastAPI 会自动回 4xx/5xx。
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    try:
        return get_wtdata_by_list(db, leaf_node_id_list)
    except Exception as e:
        # 其它内部异常 500
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


@router.post("/get_tndata_by_id")
async def xget_tndata_by_id(
    req: XxDataRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> List[Dict[str, Any]]:
    """
    获取传感器数据，成功必回 200。
    任何异常抛 HTTPException，FastAPI 会自动回 4xx/5xx
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")

    try:
        return get_tndata_by_id(db, req.xx_id , req.start_time, req.end_time)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    

@router.post("/get_fedata_by_id")
async def xget_fedata_by_id(
    req: XxDataRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> List[Dict[str, Any]]:
    """
    获取传感器数据，成功必回 200。
    任何异常抛 HTTPException，FastAPI 会自动回 4xx/5xx
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    try:
        return get_fedata_by_id(db, req.xx_id , req.start_time, req.end_time)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    

@router.post("/get_wtdata_by_id")
async def xget_wtdata_by_id(
    req: XxDataRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> List[Dict[str, Any]]:
    """
    获取传感器数据，成功必回 200。
    任何异常抛 HTTPException，FastAPI 会自动回 4xx/5xx
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        return get_wtsdata_by_id(db, req.xx_id, req.start_time, req.end_time)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


@router.post("/get_tnimages_by_id")
async def xget_tnimages_by_id(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    query: ImagesQuery,
) -> List[Dict[str, Any]]:
    """
    获取传感器图片，成功必回 200, 错误必回 4xx/5xx。
    错误处理：
    - 401 用户未登录
    - 404 资源不存在
    - 500 服务器异常
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        return get_tnimages_by_id(db, query.xx_id, query.page_size, query.page_no)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    

@router.post("/get_feimages_by_id")
async def xget_feimages_by_id(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    query: ImagesQuery,
) -> List[Dict[str, Any]]:
    """
    获取传感器图片，成功必回 200, 错误必回 4xx/5
    错误处理：
    - 401 用户未登录
    - 404 资源不存在
    - 500 服务器异常
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        return get_feimages_by_id(db, query.xx_id, query.page_size, query.page_no)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    

@router.post("/get_fehour_by_id")
async def xget_fehour_by_id(
    req: XxDataRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
)-> List[Dict[str, Any]]:
    """
    获取传感器数据，成功必回 200。
    任何异常抛 HTTPException，FastAPI 会自动回 4xx/5xx
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        return get_fehour_data(db, req.xx_id, req.start_time, req.end_time)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")

@router.get("/get_ybdevice_by_id")
async def get_ybdevice_by_id_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    device_id: str,  # 设备ID（DeviceLocalConfig.id）
) -> dict:
    """
    获取单个测报灯设备的详细信息
    通过 DeviceLocalConfig.id 查询，关联 YuanbaDevice 获取状态
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        # 1. 查询本地配置表（DeviceLocalConfig）
        config = db.execute(
            select(DeviceLocalConfig).filter(DeviceLocalConfig.id == device_id)
        ).scalar_one_or_none()
        
        if config is None:
            raise HTTPException(status_code=404, detail=f"设备 {device_id} 不存在")
        
        # 2. 查询源霸设备表获取实时状态和原始名称
        yuanba = db.execute(
            select(YuanbaDevice).filter(YuanbaDevice.device_code == config.device_code)
        ).scalar_one_or_none()
        
        # 3. 组装返回数据
        result = {
            "device_id": str(config.id),
            "device_code": config.device_code,
            "device_name": yuanba.device_name if yuanba else "未知设备",
            "custom_name": config.custom_name or (yuanba.device_name if yuanba else config.device_code),
            "position": config.position or "未设置",
            "coordi": config.coordi,  # JSON 格式坐标
            "status": yuanba.status if yuanba else "off",
            "created_at": config.created_at.isoformat() if config.created_at else None,
            "updated_at": config.updated_at.isoformat() if config.updated_at else None,
        }
        
        return {
            "code": 0,
            "msg": "ok",
            "data": result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    
@router.post("/get_ybimages_by_id")
async def xget_ybimages_by_id(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    query: ImagesQuery,
) -> List[Dict[str, Any]]:
    """
    获取测报灯设备照片列表（含YOLO识别框数据），成功必回 200, 错误必回 4xx/5xx。
    错误处理：
    - 401 用户未登录
    - 404 设备不存在
    - 500 服务器异常
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        return get_ybimages_by_id(db, query.xx_id, query.page_size, query.page_no)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    
@router.get("/get_available_device_types")
async def get_available_device_types_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> dict:
    """
    获取当前用户可查看的设备类型列表（用于前端导航栏动态显示）
    超级管理员返回所有类型，普通用户返回其管理节点下的设备类型
    """
    try:
        # 超级管理员 - 返回所有设备类型
        if current_user.authority == "1":
            return {
                "code": 0,
                "msg": "ok",
                "data": {"types": ["tn_device", "fe_device", "wt_device", "yb_device"]}
            }
        
        # 普通用户 - authority 字段存储的是 map_node_id
        node_id = int(current_user.authority)
        
        # 获取用户管理的节点信息（主要是 path）
        node = db.execute(
            select(MapNode).filter(MapNode.id == node_id)
        ).scalar_one_or_none()
        
        if not node:
            return {
                "code": 0,
                "msg": "ok",
                "data": {"types": []}
            }
        
        # 查询该节点及其所有子节点下挂载的设备类型（去重）
        # 利用 path 字段的层级关系：子节点的 path 以父节点 path 开头
        device_types = db.execute(
            select(distinct(LeafNode.from_device_table))
            .filter(LeafNode.path.like(f"{node.path}%"))
        ).scalars().all()
        
        # 过滤空值并转为列表
        types_list = [t for t in device_types if t is not None]
        
        return {
            "code": 0,
            "msg": "ok",
            "data": {"types": types_list}
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    
    
# ------------------- 源霸设备标签统计 -------------------

@router.post("/get_yb_label_stats")
async def xget_yb_label_stats(
    req: LabelStatsRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Dict[str, Any]:
    """
    获取源霸设备指定时间范围内的标签统计（用于折线图）
    返回: [{"date": "2025-01-19", "class_name": "moth", "total": 10}, ...]
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        # 如果没有提供时间范围，默认查询最近7天
        end_time = req.end_time or datetime.now()
        start_time = req.start_time or (end_time - timedelta(days=7))
        
        data = get_yb_label_stats_by_device(db, req.device_code, start_time, end_time)
        return {
            "code": 0,
            "msg": "ok",
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


@router.post("/get_yb_label_summary")
async def xget_yb_label_summary(
    req: LabelSummaryRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Dict[str, Any]:
    """
    获取源霸设备最近 N 天的标签汇总（用于卡片统计）
    返回: {"moth": 25, "larva": 10, "beetle": 5, "total": 40, "days": 7}
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        data = get_yb_label_stats_summary(db, req.device_code, req.days)
        return {
            "code": 0,
            "msg": "ok",
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


@router.post("/get_yb_label_trend")
async def xget_yb_label_trend(
    req: LabelTrendRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Dict[str, Any]:
    """
    获取源霸设备指定标签的趋势数据（单标签折线图）
    返回: [{"date": "2025-01-19", "count": 5}, ...]
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        data = get_yb_label_trend(db, req.device_code, req.class_name, req.days)
        return {
            "code": 0,
            "msg": "ok",
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# ------------------- 飞蛾设备标签统计 -------------------

@router.post("/get_fe_label_stats")
async def xget_fe_label_stats(
    req: LabelStatsRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Dict[str, Any]:
    """
    获取飞蛾设备指定时间范围内的标签统计（用于折线图）
    关联路径: t_image_label_stats -> t_image -> t_day_desc -> t_moth_day
    返回: [{"date": "2025-01-19", "class_name": "moth", "total": 10}, ...]
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        end_time = req.end_time or datetime.now()
        start_time = req.start_time or (end_time - timedelta(days=7))
        
        data = get_fe_label_stats_by_device(db, req.device_code, start_time, end_time)
        return {
            "code": 0,
            "msg": "ok",
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


@router.post("/get_fe_label_summary")
async def xget_fe_label_summary(
    req: LabelSummaryRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Dict[str, Any]:
    """
    获取飞蛾设备最近 N 天的标签汇总（用于卡片统计）
    返回: {"moth": 25, "larva": 10, "total": 35, "days": 7}
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        data = get_fe_label_stats_summary(db, req.device_code, req.days)
        return {
            "code": 0,
            "msg": "ok",
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# ------------------- 天牛设备标签统计 -------------------

@router.post("/get_tn_label_stats")
async def xget_tn_label_stats(
    req: LabelStatsRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Dict[str, Any]:
    """
    获取天牛设备指定时间范围内的标签统计（用于折线图）
    天牛和飞蛾共用 t_image_label_stats 表，结构相同
    返回: [{"date": "2025-01-19", "class_name": "moth", "total": 10}, ...]
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        end_time = req.end_time or datetime.now()
        start_time = req.start_time or (end_time - timedelta(days=7))
        
        data = get_tn_label_stats_by_device(db, req.device_code, start_time, end_time)
        return {
            "code": 0,
            "msg": "ok",
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


# ------------------- 通用对比查询 -------------------

@router.post("/compare_devices_label")
async def xcompare_devices_label(
    req: DeviceCompareRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Dict[str, Any]:
    """
    对比多个设备的指定标签数量（用于柱状图对比）
    支持混合查询飞蛾(fe)和源霸(yb)设备
    返回: [
        {"device_code": "FE001", "device_type": "fe", "device_name": "飞蛾设备1", "total": 25}, 
        {"device_code": "YB001", "device_type": "yb", "device_name": "源霸设备1", "total": 30},
        ...
    ]
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        data = compare_devices_by_label(db, req.device_codes, req.label, req.days)
        return {
            "code": 0,
            "msg": "ok",
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


@router.get("/get_device_labels")
async def xget_device_labels(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    device_code: str = Query(..., description="设备编号"),
) -> Dict[str, Any]:
    """
    获取指定设备出现的所有标签类型（用于下拉选择）
    自动判断设备类型（飞蛾/天牛/源霸）
    返回: ["moth", "larva", "beetle", ...]
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        labels = get_all_labels_by_device(db, device_code)
        return {
            "code": 0,
            "msg": "ok",
            "data": {
                "device_code": device_code,
                "labels": labels
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    
@router.post("/get_tn_label_stats")
async def xget_tn_label_stats(
    req: LabelStatsRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Dict[str, Any]:
    """
    获取天牛设备指定时间范围内的标签统计（用于折线图）
    天牛和飞蛾共用 t_image_label_stats 表，结构相同
    返回: [{"date": "2025-01-19", "class_name": "moth", "total": 10}, ...]
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        end_time = req.end_time or datetime.now()
        start_time = req.start_time or (end_time - timedelta(days=7))
        
        data = get_tn_label_stats_by_device(db, req.device_code, start_time, end_time)
        return {
            "code": 0,
            "msg": "ok",
            "data": data
        }
    except ValueError as e:
        # 设备不存在返回 404
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")


@router.post("/get_tn_label_summary")
async def xget_tn_label_summary(
    req: LabelSummaryRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Dict[str, Any]:
    """
    获取天牛设备最近 N 天的标签汇总（用于卡片统计）
    返回: {"moth": 25, "larva": 10, "total": 40, "days": 7}
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        data = get_tn_label_stats_summary(db, req.device_code, req.days)
        return {
            "code": 0,
            "msg": "ok",
            "data": data
        }
    except ValueError as e:
        # 设备不存在返回 404
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    
    
@router.post("/get_tn_label_trend")
async def xget_tn_label_trend(
    req: LabelTrendRequest,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> Dict[str, Any]:
    """
    获取天牛设备指定标签的趋势数据（单标签折线图）
    返回: [{"date": "2025-01-19", "count": 5}, ...]
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        data = get_tn_label_trend(db, req.device_code, req.class_name, req.days)
        return {
            "code": 0,
            "msg": "ok",
            "data": data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    
@router.get("/get_devices_by_node")
async def get_devices_by_node_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    map_node_id: int = Query(..., description="地图节点ID"),
) -> dict:
    """
    获取指定节点下的直接挂载设备（不包含子节点设备）
    用于设备管理页面显示特定节点下的设备列表
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        # 注意：需要导入刚才添加的函数
        from database.crud.device import get_devices_by_node_id
        devices = get_devices_by_node_id(db, map_node_id)
        return {
            "code": 0,
            "msg": "ok",
            "data": devices
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")
    

@router.get("/get_node_detail")
async def get_node_detail_endpoint(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    map_node_id: int = Query(..., description="地图节点ID"),
    include_children: bool = Query(True, description="是否包含子节点设备，默认true"),
) -> dict:
    """
    获取节点详情（坐标、层级）及该节点下的所有设备
    用于点击地点树时展示该地点的设备列表和位置信息
    """
    if current_user is None:
        raise HTTPException(status_code=401, detail="用户未登录")
    
    try:
        # 权限检查：普通用户只能查看自己权限范围内的节点
        if current_user.authority != "1":
            user_node_id = int(current_user.authority)
            # 检查目标节点是否在当前用户权限路径下
            user_node = db.execute(
                select(MapNode).filter(MapNode.id == user_node_id)
            ).scalar_one_or_none()
            
            target_node = db.execute(
                select(MapNode).filter(MapNode.id == map_node_id)
            ).scalar_one_or_none()
            
            if not user_node or not target_node:
                raise HTTPException(status_code=404, detail="节点不存在")
            
            # 目标节点的path必须以用户节点的path开头
            if not target_node.path.startswith(user_node.path):
                raise HTTPException(status_code=403, detail="无权限查看该节点")
        
        from database.crud.device import get_node_detail_with_devices
        data = get_node_detail_with_devices(db, map_node_id, include_children)
        return {
            "code": 0,
            "msg": "ok",
            "data": data
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器异常: {e}")