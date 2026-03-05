import json
import uuid 
from datetime import datetime,date
from typing import Dict, List, Any, Optional 
from sqlalchemy.orm import Session
from ..models import (
    DayDesc, Image, ImageDesc, 
    MapNode, LeafNode, FeDevice, 
    MothDay, MothHour, TnDevice, WeatherData, 
    WeatherDevice, WtDevice,DeviceLocalConfig,YuanbaDevice,YuanbaPhoto,YuanbaPhotoDetection,YuanbaLabelStats, TImageLabelStats,
    DeviceInstallationInfo,DeviceMonitorConfig
)
from sqlalchemy import and_, delete, select, func,distinct

def _get_node_name(db: Session, node_id: int) -> str:
    """根据 id 拿 name，不存在就返回空串"""
    return db.execute(
        select(MapNode.name).filter(MapNode.id == node_id)
    ).scalar_one_or_none() or "xxx"


def _group_leaves(db: Session, prefix_path: str) -> Dict[str, List[LeafNode]]:
    """
    返回: dict[剩余路径, [LeafNode, ...]]
    例如 prefix_path='0/1/7/'，某叶子 path='0/1/7/12/17/' -> 剩余路径 '12/17/'
    """
    leaves = db.execute(
        select(LeafNode).filter(LeafNode.path.like(prefix_path + "%"))
    ).scalars().all()

    groups: Dict[str, List[LeafNode]] = {}
    for leaf in leaves:
        suffix = leaf.path[len(prefix_path):]  # 去掉前缀
        groups.setdefault(suffix.rstrip("/"), []).append(leaf)
    return groups


def _build_tree(
    db: Session,
    suffix: str,
    leaves: List[LeafNode],
    id_name_cache: Dict[int, str],
    cur_path: str
) -> Dict[str, Any]:
    """
    suffix 形如 '12/17'，leaves 是挂在这个路径下的所有叶子。
    cur_path: 当前查询节点的完整路径（如 '0/1/7/'）
    返回嵌套字典：{'device':{...}, 'children':{...}}
    """
    parts = list(filter(None, suffix.split("/")))  # ['12','17']
    if not parts:
        # 直接挂在当前节点
        devices: Dict[str, List[Dict[str, Any]]] = {}
        for leaf in leaves:
            table = leaf.from_device_table
            dev_id = leaf.device_id
            
            if table == "tn_device":
                dev = db.execute(select(TnDevice).filter(TnDevice.id == dev_id)).scalar_one_or_none()
                if dev:
                    devices.setdefault(table, []).append({"id": dev.id, "name": dev.name,"code":dev.code, "coordi":json.loads(leaf.coordi)})
            elif table == "fe_device":
                dev = db.execute(select(FeDevice).filter(FeDevice.id == dev_id)).scalar_one_or_none()
                if dev:
                    devices.setdefault(table, []).append({"id": dev.id, "name": dev.name, "code":dev.code,"coordi":json.loads(leaf.coordi)})
            elif table == "wt_device":
                dev = db.execute(select(WtDevice).filter(WtDevice.id == dev_id)).scalar_one_or_none()
                if dev:
                    devices.setdefault(table, []).append({"id": dev.id, "name": dev.name,"code":dev.code, "coordi":json.loads(leaf.coordi)})
            elif table == "yb_device":
                dev = db.execute(select(DeviceLocalConfig).filter(DeviceLocalConfig.id == dev_id)).scalar_one_or_none()
                if dev:
                    yuanba = db.execute(select(YuanbaDevice).filter(YuanbaDevice.device_code == dev.device_code)).scalar_one_or_none()
                    device_name = dev.custom_name or (yuanba.device_name if yuanba else dev.device_code)
                    devices.setdefault(table, []).append({
                        "id": dev.id,
                        "name": device_name,
                        "coordi": json.loads(leaf.coordi),
                        "code": dev.device_code,
                        "status": yuanba.status if yuanba else "off"
                    })
        
        return {"ID": -1, "device": devices, "children": {}}

    # 还有子级，先处理本级
    first_id = int(parts[0])
    first_name = id_name_cache.get(first_id) or _get_node_name(db, first_id)
    id_name_cache[first_id] = first_name

    sub_suffix = "/".join(parts[1:])  # 去掉首级
    sub_leaves = [lf for lf in leaves if lf.path.endswith("/" + suffix + "/")]

    # 递归构建子树
    child_tree = _build_tree(db, sub_suffix, sub_leaves, id_name_cache, cur_path)
    
    # 处理本级可能有的设备
    current_level_devices: Dict[str, List[Dict[str, Any]]] = {}
    current_full_path = f"{cur_path}{suffix}/"
    
    for leaf in leaves:
        if leaf.path == current_full_path:
            table = leaf.from_device_table
            dev_id = leaf.device_id
            
            if table == "tn_device":
                dev = db.execute(select(TnDevice).filter(TnDevice.id == dev_id)).scalar_one_or_none()
                if dev:
                    current_level_devices.setdefault(table, []).append({"id": dev.id, "name": dev.name, "coordi":json.loads(leaf.coordi)})
            elif table == "fe_device":
                dev = db.execute(select(FeDevice).filter(FeDevice.id == dev_id)).scalar_one_or_none()
                if dev:
                    current_level_devices.setdefault(table, []).append({"id": dev.id, "name": dev.name, "coordi":json.loads(leaf.coordi)})
            elif table == "wt_device":  
                dev = db.execute(select(WtDevice).filter(WtDevice.id == dev_id)).scalar_one_or_none()
                if dev:
                    current_level_devices.setdefault(table, []).append({"id": dev.id, "name": dev.name, "coordi":json.loads(leaf.coordi)})
            elif table == "yb_device":
                dev = db.execute(select(DeviceLocalConfig).filter(DeviceLocalConfig.id == dev_id)).scalar_one_or_none()
                if dev:
                    yuanba = db.execute(select(YuanbaDevice).filter(YuanbaDevice.device_code == dev.device_code)).scalar_one_or_none()
                    device_name = dev.custom_name or (yuanba.device_name if yuanba else dev.device_code)
                    current_level_devices.setdefault(table, []).append({
                        "id": dev.id,
                        "name": device_name,
                        "coordi": json.loads(leaf.coordi),
                        "code": dev.device_code,
                        "status": yuanba.status if yuanba else "off"
                    })

    return {
        "ID": first_id,
        "device": current_level_devices,
        "children": {
            first_name: child_tree
        }
    }


def _merge(target: Dict[str, Any], source: Dict[str, Any]):
    """递归合并两个字典"""
    for k, v in source.items():
        if k in target:
            # 合并设备列表
            for tbl, devs in v.get("device", {}).items():
                if tbl not in target[k]["device"]:
                    target[k]["device"][tbl] = []
                target[k]["device"][tbl].extend(devs)
            # 递归合并子节点
            _merge(target[k]["children"], v.get("children", {}))
        else:
            target[k] = v


def _distribute_quantity(quantity: int, counts: List[int]) -> List[int]:
    """
    简单粗暴：按权重取整，剩余全部给最大项。
    保证总和 == quantity。
    """
    if not counts:
        return []

    total = sum(counts)
    if total == 0:                      # 全 0 就轮流摊
        ans = [0] * len(counts)
        for i in range(quantity):
            ans[i % len(ans)] += 1
        return ans

    # 1. 浮点权重
    floats = [quantity * c / total for c in counts]
    ints   = [int(v) for v in floats]
    remain = quantity - sum(ints)

    # 2. 找到最大项下标（并列取第一个）
    max_idx = max(range(len(counts)), key=lambda i: counts[i])

    # 3. 一把梭哈
    ints[max_idx] += remain
    return ints


def create_map_node(db: Session, name: str, par_node_id: int, coordi: str) -> MapNode:
    """
    向父节点创建子节点：
      - level = 父.level + 1
      - path  = 父.path + <新id> + '/'
    返回创建后的子节点对象
    规则：同一父节点下不允许重名
    """
    # 1. 锁定父节点
    parent = db.query(MapNode)\
               .filter(MapNode.id == par_node_id)\
               .with_for_update()\
               .one_or_none()
    if parent is None:
        raise ValueError(f"Parent node {par_node_id} not found")

    # 2. 检查该父节点下，是否存在同名的子节点
    exists = db.query(
        func.count(MapNode.id)
    ).filter(
        MapNode.path.like(f"{parent.path}%"),
        MapNode.name == name
    ).scalar()

    if exists:
        raise ValueError(f"在该父节点，节点名称 '{name}' 已存在，请使用其他名称")

    # 3. 插入新节点
    new_node = MapNode(name=name, coordi=coordi, level=parent.level + 1, path="")
    db.add(new_node)
    db.flush()

    # 4. 更新 path
    new_node.path = f"{parent.path}{new_node.id}/"
    db.commit()
    return new_node


def add_leaf_node_with_fe(
    db: Session,
    device_code: str,
    device_name: str,
    par_node_id: int,
    coordi: str,
    install_time: Optional[datetime] = None,
    installer: Optional[str] = None,
    install_location: Optional[str] = None,
    maintenance_date: Optional[datetime] = None,
) -> LeafNode:
    """添加飞蛾设备（带重复检查）"""
    # 1. 校验父节点
    parent = db.execute(
        select(MapNode).filter(MapNode.id == par_node_id).with_for_update()
    ).scalar_one_or_none()
    if parent is None:
        raise ValueError(f"Parent node {par_node_id} not found")

    # 2. 获取或创建飞蛾设备
    fe_dev = db.execute(
        select(FeDevice).filter(FeDevice.code == device_code).with_for_update()
    ).scalar_one_or_none()

    if fe_dev is None:
        fe_dev = FeDevice(code=device_code, name=device_name)
        db.add(fe_dev)
        db.flush()
    else:
        # 【关键修改】检查是否已有叶子节点关联（防止重复添加）
        existing_leaf = db.execute(
            select(LeafNode).filter(
                LeafNode.device_id == fe_dev.id,
                LeafNode.from_device_table == "fe_device"
            )
        ).scalars().first()
        if existing_leaf:
            raise ValueError(f"设备 {device_code} 已存在于地图节点中，无法重复添加")

    # 3. 创建叶子节点
    leaf = LeafNode(
        path=parent.path,
        coordi=coordi,
        device_id=fe_dev.id,
        from_device_table="fe_device"
    )
    db.add(leaf)
    
    # 4. 创建设备安装信息
    create_device_installation_info(
        db=db,
        device_code=device_code,
        install_time=install_time,
        installer=installer,
        install_location=install_location,
        maintenance_date=maintenance_date
    )
    
    db.commit()
    return leaf
def add_leaf_node_with_tn(
    db: Session,
    device_code: str,
    device_name: str,
    par_node_id: int,
    coordi: str,
    install_time: Optional[datetime] = None,
    installer: Optional[str] = None,
    install_location: Optional[str] = None,
    maintenance_date: Optional[datetime] = None,
) -> LeafNode:
    """添加天牛设备（带重复检查）"""
    parent = db.execute(
        select(MapNode).filter(MapNode.id == par_node_id).with_for_update()
    ).scalar_one_or_none()
    if parent is None:
        raise ValueError(f"Parent node {par_node_id} not found")

    tn_dev = db.execute(
        select(TnDevice).filter(TnDevice.code == device_code).with_for_update()
    ).scalar_one_or_none()

    if tn_dev is None:
        tn_dev = TnDevice(code=device_code, name=device_name)
        db.add(tn_dev)
        db.flush()
    else:
        # 检查是否已挂载
        existing_leaf = db.execute(
            select(LeafNode).filter(
                LeafNode.device_id == tn_dev.id,
                LeafNode.from_device_table == "tn_device"
            )
        ).scalars().first()
        if existing_leaf:
            raise ValueError(f"设备 {device_code} 已存在于地图节点中，无法重复添加")

    leaf = LeafNode(
        path=parent.path,
        coordi=coordi,
        device_id=tn_dev.id,
        from_device_table="tn_device"
    )
    db.add(leaf)
    
    create_device_installation_info(
        db=db,
        device_code=device_code,
        install_time=install_time,
        installer=installer,
        install_location=install_location,
        maintenance_date=maintenance_date
    )
    
    db.commit()
    return leaf

def add_leaf_node_with_wt(
    db: Session,
    device_code: str,
    device_name: str,
    par_node_id: int,
    coordi: str,
    install_time: Optional[datetime] = None,
    installer: Optional[str] = None,
    install_location: Optional[str] = None,
    maintenance_date: Optional[datetime] = None,
) -> LeafNode:
    """添加气象设备（带重复检查）"""
    parent = db.execute(
        select(MapNode).filter(MapNode.id == par_node_id).with_for_update()
    ).scalar_one_or_none()
    if parent is None:
        raise ValueError(f"Parent node {par_node_id} not found")

    # 检查 wt_device 是否已存在（注意：WT设备的逻辑稍有不同，需要先检查wt_device表）
    existing_wt = db.execute(
        select(WtDevice).filter(WtDevice.code == device_code).with_for_update()
    ).scalar_one_or_none()
    
    if existing_wt is not None:
        raise ValueError(f"天气设备 {device_code} 已存在于 wt_device 表中")

    # 查找关联的气象设备配置（可选）
    weather_device = db.execute(
        select(WeatherDevice).filter(WeatherDevice.device_id == device_code)
    ).scalar_one_or_none()
    
    from_id = weather_device.id if weather_device else None

    # 创建 wt_device
    wt_dev = WtDevice(
        code=device_code,
        name=device_name,
        from_id=from_id
    )
    db.add(wt_dev)
    db.flush()

    leaf = LeafNode(
        path=parent.path,
        coordi=coordi,
        device_id=wt_dev.id,
        from_device_table="wt_device"
    )
    db.add(leaf)
    
    create_device_installation_info(
        db=db,
        device_code=device_code,
        install_time=install_time,
        installer=installer,
        install_location=install_location,
        maintenance_date=maintenance_date
    )
    
    db.commit()
    return leaf
def get_devices_by_node_id(db: Session, map_node_id: int) -> Dict[str, List[Dict[str, Any]]]:
    """
    获取指定节点下的直接挂载设备（不包含子节点的设备）
    返回: {
        "tn_device": [{"id": "uuid", "name": "...", "code": "...", "coordi": {...}}, ...],
        "fe_device": [...],
        "wt_device": [...],
        "yb_device": [...]
    }
    """
    # 1. 获取当前节点
    cur = db.execute(
        select(MapNode).filter(MapNode.id == map_node_id)
    ).scalar_one_or_none()
    if cur is None:
        raise ValueError(f"MapNode {map_node_id} not found")
    
    cur_path = cur.path  # 如 '0/1/7/'

    # 2. 查询直接挂载在该节点下的叶子节点（path 正好等于当前节点 path）
    leaves = db.execute(
        select(LeafNode).filter(LeafNode.path == cur_path)
    ).scalars().all()

    # 3. 分类组装设备
    devices: Dict[str, List[Dict[str, Any]]] = {
        "tn_device": [],
        "fe_device": [],
        "wt_device": [],
        "yb_device": []
    }
    
    for leaf in leaves:
        table = leaf.from_device_table
        dev_id = leaf.device_id
        
        if table == "tn_device":
            dev = db.execute(select(TnDevice).filter(TnDevice.id == dev_id)).scalar_one_or_none()
            if dev:
                devices["tn_device"].append({
                    "id": str(dev.id), 
                    "name": dev.name,
                    "code": dev.code, 
                    "coordi": json.loads(leaf.coordi) if leaf.coordi else None
                })
        elif table == "fe_device":
            dev = db.execute(select(FeDevice).filter(FeDevice.id == dev_id)).scalar_one_or_none()
            if dev:
                devices["fe_device"].append({
                    "id": str(dev.id), 
                    "name": dev.name, 
                    "code": dev.code,
                    "coordi": json.loads(leaf.coordi) if leaf.coordi else None
                })
        elif table == "wt_device":
            dev = db.execute(select(WtDevice).filter(WtDevice.id == dev_id)).scalar_one_or_none()
            if dev:
                devices["wt_device"].append({
                    "id": str(dev.id), 
                    "name": dev.name, 
                    "code": dev.code,
                    "coordi": json.loads(leaf.coordi) if leaf.coordi else None
                })
        elif table == "yb_device":
            dev = db.execute(select(DeviceLocalConfig).filter(DeviceLocalConfig.id == dev_id)).scalar_one_or_none()
            if dev:
                yuanba = db.execute(select(YuanbaDevice).filter(YuanbaDevice.device_code == dev.device_code)).scalar_one_or_none()
                device_name = dev.custom_name or (yuanba.device_name if yuanba else dev.device_code)
                devices["yb_device"].append({
                    "id": str(dev.id),
                    "name": device_name,
                    "code": dev.device_code,
                    "coordi": json.loads(leaf.coordi) if leaf.coordi else None,
                    "status": yuanba.status if yuanba else "off"
                })
    
    return devices

def get_map_devices(db: Session, map_node_id: int) -> Dict[str, Any]:
    # 1. 拿到当前节点
    cur = db.execute(
        select(MapNode).filter(MapNode.id == map_node_id)
    ).scalar_one_or_none()
    if cur is None:
        raise ValueError(f"MapNode {map_node_id} not found")
    cur_path = cur.path  # 如 '0/1/7/'

    # 2. 分组叶子
    groups = _group_leaves(db, cur_path)
    
    # 3. 先处理直接挂在当前节点下的设备（suffix 为空的组）
    current_node_devices: Dict[str, List[Dict[str, Any]]] = {}
    if "" in groups:
        leaves = groups.pop("")  # 移除空后缀的组，单独处理
        # 获取直接挂在当前节点下的设备
        for leaf in leaves:
            table = leaf.from_device_table  # 'tn_device' / 'fe_device' / 'wt_device' / 'yb_device'
            dev_id = leaf.device_id
            
            if table == "tn_device":
                dev = db.execute(select(TnDevice).filter(TnDevice.id == dev_id)).scalar_one_or_none()
                if dev:
                    current_node_devices.setdefault(table, []).append({"id": dev.id, "name": dev.name,"code":dev.code, "coordi":json.loads(leaf.coordi)})
            elif table == "fe_device":
                dev = db.execute(select(FeDevice).filter(FeDevice.id == dev_id)).scalar_one_or_none()
                if dev:
                    current_node_devices.setdefault(table, []).append({"id": dev.id, "name": dev.name, "code":dev.code,"coordi":json.loads(leaf.coordi)})
            elif table == "wt_device":  
                dev = db.execute(select(WtDevice).filter(WtDevice.id == dev_id)).scalar_one_or_none()
                if dev:
                    current_node_devices.setdefault(table, []).append({"id": dev.id, "name": dev.name, "code":dev.code,"coordi":json.loads(leaf.coordi)})
            elif table == "yb_device":
                # 源霸设备：查询 DeviceLocalConfig 和 YuanbaDevice
                dev = db.execute(select(DeviceLocalConfig).filter(DeviceLocalConfig.id == dev_id)).scalar_one_or_none()
                if dev:
                    # 可选：查询源霸状态
                    yuanba = db.execute(select(YuanbaDevice).filter(YuanbaDevice.device_code == dev.device_code)).scalar_one_or_none()
                    device_name = dev.custom_name or (yuanba.device_name if yuanba else dev.device_code)
                    current_node_devices.setdefault(table, []).append({
                        "id": dev.id,
                        "name": device_name,
                        "coordi": json.loads(leaf.coordi),
                        "code": dev.device_code,
                        "status": yuanba.status if yuanba else "off"
                    })

    # 4. 构建子树
    id_name_cache: Dict[int, str] = {}
    children: Dict[str, Any] = {}
    for suffix, leaves in groups.items():
        # 传递 cur_path 给 _build_tree
        tree = _build_tree(db, suffix, leaves, id_name_cache, cur_path)
        # 把 tree 合并到 children
        _merge(children, tree["children"])

    return {
        cur.name: {
            "ID": cur.id,
            "device": current_node_devices,  # 添加当前节点的设备
            "children": children
        }
    }

def get_map_tree(db: Session, map_node_id: int) -> Dict[str, Any]:
    """
    获取地图节点树（不包含设备信息）
    返回格式:
    {
        "节点名": {
            "ID": id,
            "children": {
                "子节点名": {
                    "ID": id,
                    "children": { ... }
                }
            }
        }
    }
    """
    # 获取当前节点
    current_node = db.execute(
        select(MapNode).filter(MapNode.id == map_node_id)
    ).scalar_one_or_none()
    
    if current_node is None:
        raise ValueError(f"MapNode {map_node_id} not found")
    
    # 获取当前节点及其所有子节点（按path排序确保父节点在前）
    all_nodes = db.execute(
        select(MapNode).filter(
            MapNode.path.like(f"{current_node.path}%")
        ).order_by(MapNode.path)
    ).scalars().all()
    
    # 构建树结构：path -> 节点数据
    tree = {}
    path_map = {}  # 记录每个path对应的节点引用
    
    for node in all_nodes:
        # 创建当前节点数据结构
        node_data = {"ID": node.id,"coordi": json.loads(node.coordi), "children": {}}
        path_map[node.path] = node_data
        
        if node.path == current_node.path:
            # 根节点
            tree[node.name] = node_data
        else:
            # 找到父节点路径（去掉当前节点ID和斜杠）
            # 例如: '0/1/7/12/' -> 父路径是 '0/1/7/'
            parent_path = node.path.rsplit(f"{node.id}/", 1)[0]
            
            if parent_path in path_map:
                # 添加到父节点的children中
                parent_data = path_map[parent_path]
                parent_data["children"][node.name] = node_data
    
    return tree


def remove_map_node(db: Session, map_node_id: int) -> None:
    """
    物理删除 map_node 记录。
    只要存在子级地图节点或叶子节点，直接抛 ValueError，由路由层转 400；
    否则执行删除并提交。
    """
    node = db.execute(
        select(MapNode).filter(MapNode.id == map_node_id).with_for_update()
    ).scalar_one_or_none()
    if node is None:
        raise ValueError("节点不存在")

    # 1. 子地图节点
    if db.execute(
        select(func.count())
        .select_from(MapNode)
        .filter(MapNode.path.like(node.path + "%"), MapNode.id != node.id)
    ).scalar_one():
        raise ValueError("存在子级地图节点，无法删除")

    # 2. 叶子节点
    if db.execute(
        select(func.count())
        .select_from(LeafNode)
        .filter(LeafNode.path.like(node.path+ "%"))
    ).scalar_one():
        raise ValueError("节点或其子级下仍挂有设备，无法删除")

    # 真正删除
    db.delete(node)
    db.commit()


def remove_leaf_node(db: Session, leaf_node_id: str) -> None:
    """
    删除指定叶子节点及其关联设备（如有）。
    规则：
        1. 叶子节点不存在 -> 抛 ValueError
        2. 存在则级联删除对应设备表记录与 LeafNode 本身
    无返回值，成功即提交；失败抛异常，由路由层转 400/500
    """
    leaf = db.execute(
        select(LeafNode).filter(LeafNode.id == leaf_node_id).with_for_update()
    ).scalar_one_or_none()
    if leaf is None:
        raise ValueError("叶子节点不存在")

    # 级联删除设备 - 修复删除语法
    if leaf.from_device_table == "tn_device":
        db.execute(
            delete(TnDevice).filter(TnDevice.id == leaf.device_id)
        )
    elif leaf.from_device_table == "fe_device":
        db.execute(
            delete(FeDevice).filter(FeDevice.id == leaf.device_id)
        )
    elif leaf.from_device_table == "wt_device":
        db.execute(
            delete(WtDevice).filter(WtDevice.id == leaf.device_id)
        )

    # 删除叶子节点
    db.delete(leaf)
    db.commit()


def remove_tndevice(db: Session, tn_id: str) -> None:
    """
    删除天牛设备及其关联的叶子节点和安装信息
    """
    # 改为 scalars().first()，避免 MultipleResultsFound 错误
    leaf_node = db.execute(
        select(LeafNode).filter(
            LeafNode.device_id == tn_id,
            LeafNode.from_device_table == "tn_device"
        )
    ).scalars().first()  # <-- 修改这里
    
    if leaf_node is None:
        raise ValueError(f"天牛设备 {tn_id} 对应的叶子节点不存在")
    
    # 获取设备编码
    device = db.execute(
        select(TnDevice).filter(TnDevice.id == tn_id)
    ).scalar_one_or_none()
    
    if device:
        try:
            delete_device_installation_info(db, device.code)
        except Exception:
            db.rollback()
    
    # 调用 remove_leaf_node 进行删除（会自动级联删除设备）
    remove_leaf_node(db, str(leaf_node.id))



def remove_fedevice(db: Session, fe_id: str) -> None:
    """
    删除飞蛾设备及其关联的叶子节点和安装信息
    """
    leaf_node = db.execute(
        select(LeafNode).filter(
            LeafNode.device_id == fe_id,
            LeafNode.from_device_table == "fe_device"
        )
    ).scalar_one_or_none()
    
    if leaf_node is None:
        raise ValueError(f"飞蛾设备 {fe_id} 对应的叶子节点不存在")
    
    # 获取设备编码
    device = db.execute(
        select(FeDevice).filter(FeDevice.id == fe_id)
    ).scalar_one_or_none()
    
    if device:
        delete_device_installation_info(db, device.code)
    
    remove_leaf_node(db, str(leaf_node.id))


def remove_wtdevice(db: Session, wt_id: str) -> None:
    """
    删除天气设备及其关联的叶子节点和安装信息
    """
    leaf_node = db.execute(
        select(LeafNode).filter(
            LeafNode.device_id == wt_id,
            LeafNode.from_device_table == "wt_device"
        )
    ).scalar_one_or_none()
    
    if leaf_node is None:
        raise ValueError(f"天气设备 {wt_id} 对应的叶子节点不存在")
    
    # 获取设备编码
    device = db.execute(
        select(WtDevice).filter(WtDevice.id == wt_id)
    ).scalar_one_or_none()
    
    if device:
        delete_device_installation_info(db, device.code)
    
    remove_leaf_node(db, str(leaf_node.id))

def get_tndata_by_list(db: Session, tn_id_list: List[str]) -> List[Dict[str, Any]]:
    """
    根据天牛设备ID列表，查询每个设备最新的图片及描述信息
    
    参数:
        db: 数据库会话
        leaf_node_id_list: 天牛设备UUID字符串列表
        
    返回:
        设备信息和图片描述的组合列表
        [{ID, code, name, quantity, box_coords}, ...]
    """
    results = []
    
    for device_id in tn_id_list:
        result = {
            "ID": device_id,
            "code": "",
            "name": "",
            "quantity": 0,
            "box_coords": ""
        }
        
        # 1. 查询设备信息
        device = db.execute(
            select(TnDevice).filter(TnDevice.id == device_id)
        ).scalar_one_or_none()
        
        if not device:
            # 设备不存在，返回空数据
            results.append(result)
            continue
        
        # 填充设备基础信息
        result["code"] = device.code
        result["name"] = device.name
        
        # 2. 查询最新的图片描述信息
        # 使用子查询获取每个设备的最新图片时间
        latest_image = db.execute(
            select(Image, ImageDesc)
            .join(ImageDesc, Image.id == ImageDesc.image_id, isouter=True)
            .filter(
                Image.image_path.like(f"/{device.code}/%"),
                ImageDesc.id.isnot(None)  # 确保有图片描述
            )
            .order_by(Image.time_minute.desc())
            .limit(1)
        ).first()
        
        if latest_image:
            # 提取图片描述信息
            image, image_desc = latest_image
            if image_desc:
                result["quantity"] = image_desc.quantity
                result["box_coords"] = image_desc.box_coords
        
        results.append(result)
    
    return results


def get_fedata_by_list(db: Session, fe_id_list: List[str]) -> List[Dict[str, Any]]:
    """
    根据飞蛾设备ID列表，查询每个设备最新的天描述数据及图片描述信息
    
    参数:
        db: 数据库会话
        fe_id_list: 飞蛾设备UUID字符串列表
        
    返回:
        设备信息和天描述、图片描述的组合列表
        [{ID, code, name, time, maxt, mint, avgt, maxh, minh, avgh, quantity}, ...]
    """
    results = []
    
    for device_id in fe_id_list:
        result = {
            "ID": device_id,
            "code": "",
            "name": "",
            "time": None,
            "maxt": 0.0,
            "mint": 0.0,
            "avgt": 0.0,
            "maxh": 0.0,
            "minh": 0.0,
            "avgh": 0.0,
            "quantity": 0
        }
        
        # 1. 查询设备信息
        device = db.execute(
            select(FeDevice).filter(FeDevice.id == device_id)
        ).scalar_one_or_none()
        
        if not device:
            # 设备不存在，返回空数据
            results.append(result)
            continue
        
        # 填充设备基础信息
        result["code"] = device.code
        result["name"] = device.name
        
        # 2. 查询最新的带有天描述的数据
        # 关联 MothDay 和 DayDesc，按 time_hour 降序
        latest_day_info = db.execute(
            select(MothDay, DayDesc)
            .join(DayDesc, MothDay.id == DayDesc.moth_day_id)
            .filter(MothDay.device_no == device.code)
            .order_by(MothDay.time_hour.desc())
            .limit(1)
        ).first()
        
        if not latest_day_info:
            # 没有找到带有天描述的数据
            results.append(result)
            continue
        
        moth_day, day_desc = latest_day_info
        
        # 填充天描述信息
        result["time"] = moth_day.time_hour
        result["maxt"] = float(day_desc.max_temp) if day_desc.max_temp else 0.0
        result["mint"] = float(day_desc.min_temp) if day_desc.min_temp else 0.0
        result["avgt"] = float(day_desc.avg_temp) if day_desc.avg_temp else 0.0
        result["maxh"] = float(day_desc.max_humidity) if day_desc.max_humidity else 0.0
        result["minh"] = float(day_desc.min_humidity) if day_desc.min_humidity else 0.0
        result["avgh"] = float(day_desc.avg_humidity) if day_desc.avg_humidity else 0.0
        
        # 3. 查询图片描述信息
        if day_desc.image_id:
            image_desc = db.execute(
                select(ImageDesc)
                .filter(ImageDesc.image_id == day_desc.image_id)
            ).scalar_one_or_none()
            
            if image_desc:
                result["quantity"] = image_desc.quantity
        
        results.append(result)
    
    return results


def get_wtdata_by_list(db: Session, wt_id_list: List[str]) -> List[Dict[str, Any]]:
    """
    根据天气设备ID列表，查询每个设备最新的气象数据
    
    参数:
        db: 数据库会话
        wt_id_list: 天气设备UUID字符串列表
        
    返回:
        设备信息和最新气象数据的组合列表
        [{ID, code, name, wind_speed, temperature, humidity, pressure, light_intensity, rainfall}, ...]
    """
    results = []
    
    for device_id in wt_id_list:
        # 1. 查询wt_device获取code和name
        wt_device = db.execute(
            select(WtDevice).filter(WtDevice.id == device_id)
        ).scalar_one_or_none()
        
        # 设备不存在则静默跳过
        if wt_device is None:
            continue
        
        # 2. 查询该设备最新的气象数据（按created_at降序取第一条）
        latest_data = db.execute(
            select(WeatherData)
            .filter(WeatherData.device_id == wt_device.code)
            .order_by(WeatherData.created_at.desc())
            .limit(1)
        ).scalar_one_or_none()
        
        # 没有气象数据则静默跳过
        if latest_data is None:
            continue
        
        # 3. 组装结果
        result = {
            "ID": device_id,
            "code": wt_device.code,
            "name": wt_device.name,
            "wind_speed": float(latest_data.wind_speed) if latest_data.wind_speed is not None else None,
            "wind_direction":float(latest_data.wind_direction) if latest_data.wind_direction is not None else None,
            "temperature": float(latest_data.temperature) if latest_data.temperature is not None else None,
            "humidity": float(latest_data.humidity) if latest_data.humidity is not None else None,
            "pressure": float(latest_data.pressure) if latest_data.pressure is not None else None,
            "light_intensity": float(latest_data.light_intensity) if latest_data.light_intensity is not None else None,
            "rainfall": float(latest_data.rainfall) if latest_data.rainfall is not None else None
        }
        results.append(result)
    
    return results


def get_tndata_by_id(
    db: Session,
    tn_id: str,
    start_time: datetime,
    end_time: datetime
) -> List[Dict[str, Any]]:
    """
    根据天牛设备 id 查询指定时间段内、有描述的图片记录
    返回: [{"time": 图片时间, "number": 描述数量}, ...] 按时间降序（最新数据在前）
    设备不存在 raise ValueError
    """
    # 1. 拿设备 code
    code = db.scalar(select(TnDevice.code).filter_by(id=tn_id))
    if code is None:
        raise ValueError("节点不存在")

    # 2. 先查图片，再 left join 描述，确保不漏图片
    stmt = (
        select(Image.time_minute, ImageDesc.quantity)
        .join(ImageDesc, and_(ImageDesc.image_id == Image.id), isouter=True)
        .filter(
            Image.image_path.like(f"/{code}/%"),
            Image.time_minute >= start_time,
            Image.time_minute <= end_time
        )
        .order_by(Image.time_minute.desc())  # 修改：降序排列，最新数据在前
    )

    rows = db.execute(stmt).all()

    # 3. 组装结果；无描述时 quantity 用 0
    return [
        {"time": row.time_minute, "number": row.quantity or 0}
        for row in rows
    ]


def get_fedata_by_id(
    db: Session,
    fe_id: str,
    start_time: datetime,
    end_time: datetime
) -> List[Dict[str, Any]]:
    """
    根据飞蛾设备 ID 和时间范围查询天描述数据及图片描述信息
    
    参数:
        db: 数据库会话
        fe_id: 飞蛾设备UUID
        start_time: 起始时间
        end_time: 结束时间
        
    返回:
        天描述和图片描述的组合列表（按时间降序，最新数据在前）
        [{time, maxt, mint, avgt, maxh, minh, avgh, quantity}, ...]
    """
    # 1. 查询设备信息
    device = db.execute(
        select(FeDevice).filter(FeDevice.id == fe_id)
    ).scalar_one_or_none()
    
    if not device:
        raise ValueError(f"飞蛾设备 {fe_id} 不存在")
    
    # 2. 查询指定时间范围内带有天描述的数据（按时间降序）
    day_data_list = db.execute(
        select(MothDay.time_hour, DayDesc, ImageDesc.quantity)
        .join(DayDesc, MothDay.id == DayDesc.moth_day_id)
        .join(ImageDesc, DayDesc.image_id == ImageDesc.image_id, isouter=True)
        .filter(
            MothDay.device_no == device.code,
            MothDay.time_hour >= start_time,
            MothDay.time_hour <= end_time
        )
        .order_by(MothDay.time_hour.desc())  # 修改：降序排列，最新数据在前
    ).all()
    
    # 3. 组装结果
    results = []
    for time_hour, day_desc, quantity in day_data_list:
        result = {
            "time": time_hour,
            "maxt": float(day_desc.max_temp) if day_desc.max_temp else 0.0,
            "mint": float(day_desc.min_temp) if day_desc.min_temp else 0.0,
            "avgt": float(day_desc.avg_temp) if day_desc.avg_temp else 0.0,
            "maxh": float(day_desc.max_humidity) if day_desc.max_humidity else 0.0,
            "minh": float(day_desc.min_humidity) if day_desc.min_humidity else 0.0,
            "avgh": float(day_desc.avg_humidity) if day_desc.avg_humidity else 0.0,
            "quantity": quantity or 0  # 图片描述数量，如果没有则为0
        }
        results.append(result)
    
    return results


def get_wtsdata_by_id(
    db: Session,
    wt_id: str,
    start_time: datetime,
    end_time: datetime
) -> List[Dict[str, Any]]:
    """
    根据气象设备 id 获取指定时间段内的气象数据记录
    返回: [{time, ID, code, name, wind_speed, temperature, humidity, pressure, light_intensity, rainfall}, ...] 按时间降序（最新数据在前）
    设备不存在 raise ValueError
    """
    # 1. 查询设备信息
    device = db.execute(
        select(WtDevice).filter(WtDevice.id == wt_id)
    ).scalar_one_or_none()
    
    if device is None:
        raise ValueError(f"气象设备 {wt_id} 不存在")
    
    # 2. 查询指定时间范围内的气象数据（按created_at降序，最新数据在前）
    weather_data_list = db.execute(
        select(WeatherData)
        .filter(
            WeatherData.device_id == device.code,
            WeatherData.created_at >= start_time,
            WeatherData.created_at <= end_time
        )
        .order_by(WeatherData.created_at.desc())
    ).scalars().all()
    
    # 3. 组装结果
    results = []
    for data in weather_data_list:
        result = {
            "time": data.created_at,
            "ID": wt_id,
            "code": device.code,
            "name": device.name,
            "wind_speed": float(data.wind_speed) if data.wind_speed is not None else None,
            "wind_direction":float(data.wind_direction) if data.wind_direction is not None else None,
            "temperature": float(data.temperature) if data.temperature is not None else None,
            "humidity": float(data.humidity) if data.humidity is not None else None,
            "pressure": float(data.pressure) if data.pressure is not None else None,
            "light_intensity": float(data.light_intensity) if data.light_intensity is not None else None,
            "rainfall": float(data.rainfall) if data.rainfall is not None else None
        }
        results.append(result)
    
    return results


def get_tnimages_by_id(
    db: Session,
    tn_id: str,
    page_size: int,
    page_no: int
) -> List[Dict[str, Any]]:
    """
    根据天牛设备 id 分页获取其所有图片（含描述或无描述）
    返回: 按 time_minute 倒序，越新的越靠前
    设备不存在 raise ValueError
    """
    # 1. 检查设备是否存在
    device = db.scalar(select(TnDevice).filter_by(id=tn_id))
    if device is None:
        raise ValueError("节点不存在")

    code = device.code

    # 2. 主查询：左连接保证无描述的也返回
    stmt = (
        select(
            Image.id,
            Image.time_minute,
            Image.image_path,
            ImageDesc.quantity,
            ImageDesc.box_coords
        )
        .join(ImageDesc, and_(ImageDesc.image_id == Image.id), isouter=True)
        .filter(Image.image_path.like(f"/{code}/%"))
        .order_by(Image.time_minute.desc())   # 新→旧
    )

    # 3. 分页
    offset = (page_no - 1) * page_size
    stmt = stmt.limit(page_size).offset(offset)

    rows = db.execute(stmt).all()

    # 4. 组装结果，无描述时给默认值
    return [
        {
            "imageid": row.id,
            "time": row.time_minute,
            "imgpath": row.image_path,
            "quantity": row.quantity or 0,
            "box_coords": row.box_coords or ""
        }
        for row in rows
    ]


def get_feimages_by_id(
    db: Session,
    fe_id: str,
    page_size: int,
    page_no: int
) -> List[Dict[str, Any]]:
    """
    根据飞蛾设备 id 分页获取其所有图片（含描述或无描述）
    返回: 按 time_minute 倒序，越新的越靠前
    设备不存在 raise ValueError
    """
    # 1. 检查设备是否存在
    device = db.scalar(select(FeDevice).filter_by(id=fe_id))
    if device is None:
        raise ValueError("节点不存在")

    code = device.code

    # 2. 主查询：左连接保证无描述的也返回
    stmt = (
        select(
            Image.id,
            Image.time_minute,
            Image.image_path,
            ImageDesc.quantity,
            ImageDesc.box_coords
        )
        .join(ImageDesc, and_(ImageDesc.image_id == Image.id), isouter=True)
        .filter(Image.image_path.like(f"/{code}/%"))
        .order_by(Image.time_minute.desc())   # 新→旧
    )

    # 3. 分页
    offset = (page_no - 1) * page_size
    stmt = stmt.limit(page_size).offset(offset)

    rows = db.execute(stmt).all()

    # 4. 组装结果，无描述时给默认值
    return [
        {
            "imageid": row.id,
            "time": row.time_minute,
            "imgpath": row.image_path,
            "quantity": row.quantity or 0,
            "box_coords": row.box_coords or ""
        }
        for row in rows
    ]


def set_image_desc(
    db: Session,
    image_id: str,
    quantity: int,
    box_coords: str
) -> None:
    """
    为图片设置描述信息。
    若该图片已有描述记录，则更新；否则新建。
    """
    # 1. 检查图片是否存在
    image = db.scalar(select(Image).filter_by(id=image_id))
    if image is None:
        raise ValueError("图片不存在")

    # 2. 看是否已有描述
    desc = db.scalar(
        select(ImageDesc).filter_by(image_id=image_id).with_for_update()
    )

    if desc:
        # 3. 更新已有记录
        desc.quantity = quantity
        desc.box_coords = box_coords
    else:
        # 4. 新建描述记录
        desc = ImageDesc(
            image_id=image_id,
            quantity=quantity,
            box_coords=box_coords
        )
        db.add(desc)

    db.commit()
   

def get_fehour_data(
    db: Session,
    fe_id: str,
    start_time: datetime,
    end_time: datetime,
) -> List[Dict[str, Any]]:
    """
    返回指定飞蛾设备、指定时间范围内：
    所有小时粒度的数据，并按时间降序排列。
    格式：
    [
      { "time": datetime,
        "temperature": float,
        "humidity": float,
        "quantity": int  // 改为：原始电击次数（t_moth_hour.count）
      },
      ...
    ]
    """
    # 1. 设备存在性检查
    device = db.scalar(select(FeDevice).filter_by(id=fe_id))
    if device is None:
        raise ValueError(f"飞蛾设备 {fe_id} 不存在")

    # 2. 取出所有在时间段内、且有 DayDesc 的"任务天"
    day_rows = db.execute(
        select(MothDay, DayDesc, ImageDesc.quantity)
        .join(DayDesc, MothDay.id == DayDesc.moth_day_id)
        .join(ImageDesc, DayDesc.image_id == ImageDesc.image_id, isouter=True)
        .filter(
            MothDay.device_no == device.code,
            MothDay.time_hour >= start_time,
            MothDay.time_hour <= end_time
        )
        .order_by(MothDay.time_hour.desc())
    ).all()

    if not day_rows:
        return []

    # 3. 对每一天处理
    result: List[Dict[str, Any]] = []
    for moth_day, day_desc, img_quantity in day_rows:
        # 3.1 取出当天所有小时数据（按小时倒序）
        hours = db.execute(
            select(MothHour)
            .filter(MothHour.moth_day_id == moth_day.id)
            .order_by(MothHour.time_minute.desc())
        ).scalars().all()

        if not hours:
            continue

        # 3.2 组装最终行（直接返回原始count，不再分配）
        for h in hours:
            result.append({
                "time": h.time_minute,
                "temperature": float(h.temperature),
                "humidity": float(h.humidity),
                "quantity": h.count  # ← 关键修改：返回原始电击数，而非分配后的识别数
            })

    # 4. 整体再按时间倒序（保险起见）
    result.sort(key=lambda x: x["time"], reverse=True)
    return result

def add_leaf_node_with_yb(
    db: Session,
    device_code: str,
    device_name: str,
    position: str,
    par_node_id: int,
    coordi: str,
    install_time: Optional[datetime] = None,
    installer: Optional[str] = None,
    install_location: Optional[str] = None,
    maintenance_date: Optional[datetime] = None,
) -> LeafNode:
    """添加源霸设备（带重复检查）"""
    parent = db.execute(
        select(MapNode).filter(MapNode.id == par_node_id).with_for_update()
    ).scalar_one_or_none()
    if parent is None:
        raise ValueError(f"Parent node {par_node_id} not found")

    # 检查是否已存在
    existing = db.execute(
        select(DeviceLocalConfig).filter(DeviceLocalConfig.device_code == device_code)
    ).scalar_one_or_none()

    if existing is not None:
        raise ValueError(f"设备 {device_code} 已接入平台")

    # 创建设备配置
    new_dev = DeviceLocalConfig(
        device_code=device_code,
        custom_name=device_name,
        position=position,
        coordi=coordi
    )
    db.add(new_dev)
    db.flush()

    leaf = LeafNode(
        path=parent.path,
        coordi=coordi,
        device_id=new_dev.id,
        from_device_table="yb_device"
    )
    db.add(leaf)
    
    actual_install_location = install_location if install_location else position
    
    create_device_installation_info(
        db=db,
        device_code=device_code,
        install_time=install_time,
        installer=installer,
        install_location=actual_install_location,
        maintenance_date=maintenance_date
    )
    
    db.commit()
    return leaf


def remove_ybdevice(db: Session, yb_id: str) -> None:
    """
    删除源霸设备及其关联的叶子节点和安装信息
    """
    leaf_node = db.execute(
        select(LeafNode).filter(
            LeafNode.device_id == yb_id,
            LeafNode.from_device_table == "yb_device"
        )
    ).scalar_one_or_none()
    
    if leaf_node is None:
        raise ValueError(f"源霸设备 {yb_id} 对应的叶子节点不存在")
    
    # 获取设备编码
    config = db.execute(
        select(DeviceLocalConfig).filter(DeviceLocalConfig.id == yb_id)
    ).scalar_one_or_none()
    
    if config:
        delete_device_installation_info(db, config.device_code)
        # 级联删除设备配置
        db.execute(
            delete(DeviceLocalConfig).filter(DeviceLocalConfig.id == yb_id)
        )
    
    db.delete(leaf_node)
    db.commit()



def update_ybdevice_config(
    db: Session,
    yb_id: str,
    custom_name: Optional[str] = None,
    position: Optional[str] = None,
    coordi: Optional[str] = None
):
    """更新设备配置"""
    dev = db.execute(
        select(DeviceLocalConfig).filter(DeviceLocalConfig.id == yb_id).with_for_update()
    ).scalar_one_or_none()
    
    if dev is None:
        raise ValueError(f"设备 {yb_id} 不存在")
    
    if custom_name is not None:
        dev.custom_name = custom_name
    if position is not None:
        dev.position = position
    if coordi is not None:
        dev.coordi = coordi
        # 同步更新叶子节点坐标
        leaf = db.execute(
            select(LeafNode).filter(
                LeafNode.device_id == yb_id,
                LeafNode.from_device_table == "yb_device"
            )
        ).scalar_one_or_none()
        if leaf:
            leaf.coordi = coordi
    
    db.commit()
    return dev


def get_ybdata_by_list(db: Session, yb_id_list: List[str]) -> List[Dict[str, Any]]:
    """获取多个测报灯设备信息"""
    results = []
    
    for device_id in yb_id_list:
        result = {
            "ID": device_id,
            "code": "",
            "name": "",
            "custom_name": "",
            "status": "off",
            "position": "",
            "coordi": None
        }
        try:
            uuid.UUID(device_id)
        except ValueError:
            results.append(result)
            continue        
        # 查本地配置
        config = db.execute(
            select(DeviceLocalConfig).filter(DeviceLocalConfig.id == device_id)
        ).scalar_one_or_none()
        
        if not config:
            results.append(result)
            continue
        
        # 查源霸原始数据获取 name/status
        yuanba = db.execute(
            select(YuanbaDevice).filter(YuanbaDevice.device_code == config.device_code)
        ).scalar_one_or_none()
        
        result["code"] = config.device_code
        result["name"] = yuanba.device_name if yuanba else "未知"
        result["custom_name"] = config.custom_name or yuanba.device_name if yuanba else "未命名"
        result["status"] = yuanba.status if yuanba else "off"
        result["position"] = config.position or "未设置"
        result["coordi"] = json.loads(config.coordi) if config.coordi else None
        
        results.append(result)
    
    return results


def get_ybimages_by_id(
    db: Session,
    yb_id: str,
    page_size: int,
    page_no: int
) -> List[Dict[str, Any]]:
    """
    根据测报灯设备 id 分页获取其所有照片（含识别框数据）
    返回: 按 created_at 倒序，越新的越靠前
    设备不存在 raise ValueError
    """
    # 1. 检查设备是否存在（通过 DeviceLocalConfig 表）
    config = db.scalar(select(DeviceLocalConfig).filter_by(id=yb_id))
    if config is None:
        raise ValueError("设备不存在")
    
    device_code = config.device_code

    # 2. 主查询：左连接保证无识别结果的也返回
    stmt = (
        select(
            YuanbaPhoto.id,
            YuanbaPhoto.img_name,
            YuanbaPhoto.local_path,
            YuanbaPhoto.crt_time,
            YuanbaPhoto.status.label("photo_status"),
            YuanbaPhotoDetection.box_coords,
            YuanbaPhotoDetection.status.label("detection_status")
        )
        .join(
            YuanbaPhotoDetection, 
            and_(YuanbaPhotoDetection.photo_id == YuanbaPhoto.id), 
            isouter=True
        )
        .filter(YuanbaPhoto.device_code == device_code)
        .order_by(YuanbaPhoto.crt_time.desc())   # 新→旧
    )

    # 3. 分页
    offset = (page_no - 1) * page_size
    stmt = stmt.limit(page_size).offset(offset)

    rows = db.execute(stmt).all()

    # 4. 组装结果
    return [
        {
            "imageid": str(row.id),
            "imgname": row.img_name,
            "imgpath": row.local_path,
            "time": row.crt_time,
            "photo_status": row.photo_status,  # pending/completed/failed
            "box_coords": row.box_coords or [],  # JSON 格式识别框，无数据返回空数组
            "detection_status": row.detection_status or "pending"  # 识别状态
        }
        for row in rows
    ]
    
from sqlalchemy import func, and_
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

# 导入新增的 Model（假设已在 models.py 定义）
from ..models import YuanbaLabelStats, TImageLabelStats


# ============================================
# 源霸设备标签统计 CRUD
# ============================================

def get_yb_label_stats_by_device(
    db: Session,
    device_code: str,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None
) -> List[Dict[str, Any]]:
    """
    获取源霸设备指定时间范围内的标签统计（用于折线图）
    返回: [{"date": "2025-01-19", "class_name": "moth", "total": 10}, ...]
    """
    # 构建基础查询
    stmt = (
        select(
            func.date(YuanbaPhoto.crt_time).label("date"),
            YuanbaLabelStats.class_name,
            func.sum(YuanbaLabelStats.count).label("total")
        )
        .join(YuanbaPhoto, YuanbaLabelStats.photo_id == YuanbaPhoto.id)
        .filter(YuanbaPhoto.device_code == device_code)
        .group_by(func.date(YuanbaPhoto.crt_time), YuanbaLabelStats.class_name)
        .order_by(func.date(YuanbaPhoto.crt_time))
    )
    
    # 添加时间过滤
    if start_time:
        stmt = stmt.filter(YuanbaPhoto.crt_time >= start_time)
    if end_time:
        stmt = stmt.filter(YuanbaPhoto.crt_time <= end_time)
    
    rows = db.execute(stmt).all()
    
    return [
        {
            "date": str(row.date),
            "class_name": row.class_name,
            "total": int(row.total or 0)
        }
        for row in rows
    ]


def get_yb_label_stats_summary(
    db: Session,
    device_code: str,
    days: int = 7
) -> Dict[str, Any]:
    """
    获取源霸设备最近 N 天的标签汇总（用于卡片统计）
    返回: {"moth": 25, "larva": 10, "beetle": 5, "total": 40}
    """
    start_date = datetime.now() - timedelta(days=days)
    
    stmt = (
        select(
            YuanbaLabelStats.class_name,
            func.sum(YuanbaLabelStats.count).label("total")
        )
        .join(YuanbaPhoto, YuanbaLabelStats.photo_id == YuanbaPhoto.id)
        .filter(
            YuanbaPhoto.device_code == device_code,
            YuanbaPhoto.crt_time >= start_date
        )
        .group_by(YuanbaLabelStats.class_name)
    )
    
    rows = db.execute(stmt).all()
    
    result = {row.class_name: int(row.total or 0) for row in rows}
    result["total"] = sum(result.values())
    result["days"] = days
    
    return result


def get_yb_label_trend(
    db: Session,
    device_code: str,
    class_name: str,
    days: int = 30
) -> List[Dict[str, Any]]:
    """
    获取指定标签的趋势数据（单标签折线图）
    返回: [{"date": "2025-01-19", "count": 5}, ...]
    """
    start_date = datetime.now() - timedelta(days=days)
    
    stmt = (
        select(
            func.date(YuanbaPhoto.crt_time).label("date"),
            func.sum(YuanbaLabelStats.count).label("count")
        )
        .join(YuanbaPhoto, YuanbaLabelStats.photo_id == YuanbaPhoto.id)
        .filter(
            YuanbaPhoto.device_code == device_code,
            YuanbaLabelStats.class_name == class_name,
            YuanbaPhoto.crt_time >= start_date
        )
        .group_by(func.date(YuanbaPhoto.crt_time))
        .order_by(func.date(YuanbaPhoto.crt_time))
    )
    
    rows = db.execute(stmt).all()
    
    return [
        {"date": str(row.date), "count": int(row.count or 0)}
        for row in rows
    ]


# ============================================
# 飞蛾/天牛设备标签统计 CRUD
# ============================================

def get_fe_label_stats_by_device(
    db: Session,
    device_code: str,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None
) -> List[Dict[str, Any]]:
    """
    获取飞蛾设备指定时间范围内的标签统计
    关联路径: t_image_label_stats -> t_image -> t_day_desc -> t_moth_day
    """
    stmt = (
        select(
            func.date(MothDay.time_hour).label("date"),
            TImageLabelStats.class_name,
            func.sum(TImageLabelStats.count).label("total")
        )
        .join(Image, TImageLabelStats.image_id == Image.id)
        .join(DayDesc, Image.id == DayDesc.image_id)
        .join(MothDay, DayDesc.moth_day_id == MothDay.id)
        .filter(MothDay.device_no == device_code)
        .group_by(func.date(MothDay.time_hour), TImageLabelStats.class_name)
        .order_by(func.date(MothDay.time_hour))
    )
    
    if start_time:
        stmt = stmt.filter(MothDay.time_hour >= start_time)
    if end_time:
        stmt = stmt.filter(MothDay.time_hour <= end_time)
    
    rows = db.execute(stmt).all()
    
    return [
        {
            "date": str(row.date),
            "class_name": row.class_name,
            "total": int(row.total or 0)
        }
        for row in rows
    ]


def get_fe_label_stats_summary(
    db: Session,
    device_code: str,
    days: int = 7
) -> Dict[str, Any]:
    """
    获取飞蛾设备最近 N 天的标签汇总
    """
    start_date = datetime.now() - timedelta(days=days)
    
    stmt = (
        select(
            TImageLabelStats.class_name,
            func.sum(TImageLabelStats.count).label("total")
        )
        .join(Image, TImageLabelStats.image_id == Image.id)
        .join(DayDesc, Image.id == DayDesc.image_id)
        .join(MothDay, DayDesc.moth_day_id == MothDay.id)
        .filter(
            MothDay.device_no == device_code,
            MothDay.time_hour >= start_date
        )
        .group_by(TImageLabelStats.class_name)
    )
    
    rows = db.execute(stmt).all()
    
    result = {row.class_name: int(row.total or 0) for row in rows}
    result["total"] = sum(result.values())
    result["days"] = days
    
    return result

def get_tn_label_stats_summary(
    db: Session,
    device_code: str,
    days: int = 7
) -> Dict[str, Any]:
    """
    获取天牛设备最近 N 天的标签汇总（用于卡片统计）
    返回: {"moth": 25, "larva": 10, "total": 40, "days": 7, "details": {...}}
    """
    # 1. 先验证设备是否存在（关键修改）
    tn_dev = db.scalar(select(TnDevice).filter_by(code=device_code))
    if not tn_dev:
        raise ValueError(f"天牛设备 {device_code} 不存在")
    
    start_date = datetime.now() - timedelta(days=days)
    
    stmt = (
        select(
            TImageLabelStats.class_name,
            func.sum(TImageLabelStats.count).label("total")
        )
        .join(Image, TImageLabelStats.image_id == Image.id)
        .filter(
            Image.image_path.like(f"/{device_code}/%"),
            Image.time_minute >= start_date
        )
        .group_by(TImageLabelStats.class_name)
    )
    
    rows = db.execute(stmt).all()
    
    result: Dict[str, Any] = {row.class_name: int(row.total or 0) for row in rows}
    result["total"] = sum(result.values())
    result["days"] = days
    result["details"] = {k: v for k, v in result.items() if k not in ["total", "days"]}
    
    return result

def get_tn_label_stats_by_device(
    db: Session,
    device_code: str,
    start_time: Optional[datetime] = None,
    end_time: Optional[datetime] = None
) -> List[Dict[str, Any]]:
    """
    获取天牛设备指定时间范围内的标签统计（用于折线图）
    天牛设备数据路径: t_image_label_stats -> t_image（通过 image_path 关联设备）
    返回: [{"date": "2025-01-19", "class_name": "moth", "total": 10}, ...]
    """
    # 1. 先验证设备是否存在（关键修改）
    tn_dev = db.scalar(select(TnDevice).filter_by(code=device_code))
    if not tn_dev:
        raise ValueError(f"天牛设备 {device_code} 不存在")
    
    stmt = (
        select(
            func.date(Image.time_minute).label("date"),
            TImageLabelStats.class_name,
            func.sum(TImageLabelStats.count).label("total")
        )
        .join(Image, TImageLabelStats.image_id == Image.id)
        .filter(Image.image_path.like(f"/{device_code}/%"))
        .group_by(func.date(Image.time_minute), TImageLabelStats.class_name)
        .order_by(func.date(Image.time_minute))
    )
    
    if start_time:
        stmt = stmt.filter(Image.time_minute >= start_time)
    if end_time:
        stmt = stmt.filter(Image.time_minute <= end_time)
    
    rows = db.execute(stmt).all()
    
    return [
        {
            "date": str(row.date),
            "class_name": row.class_name,
            "total": int(row.total or 0)
        }
        for row in rows
    ]

# ============================================
# 通用聚合查询（多设备对比）
# ============================================

def compare_devices_by_label(
    db: Session,
    device_codes: List[str],
    label: str,
    days: int = 7
) -> List[Dict[str, Any]]:
    """
    对比多个设备的指定标签数量（用于柱状图对比）
    支持混合查询飞蛾和源霸设备
    返回: [{"device_code": "FE001", "device_type": "fe", "total": 25}, ...]
    """
    results = []
    start_date = datetime.now() - timedelta(days=days)
    
    for code in device_codes:
        # 先判断设备类型
        fe_dev = db.scalar(select(FeDevice).filter_by(code=code))
        if fe_dev:
            # 飞蛾设备
            stmt = (
                select(func.sum(TImageLabelStats.count))
                .join(Image, TImageLabelStats.image_id == Image.id)
                .join(DayDesc, Image.id == DayDesc.image_id)
                .join(MothDay, DayDesc.moth_day_id == MothDay.id)
                .filter(
                    MothDay.device_no == code,
                    TImageLabelStats.class_name == label,
                    MothDay.time_hour >= start_date
                )
            )
            total = db.scalar(stmt) or 0
            results.append({
                "device_code": code,
                "device_type": "fe",
                "device_name": fe_dev.name,
                "total": int(total)
            })
            continue
            
        # 源霸设备
        yb_dev = db.scalar(select(YuanbaDevice).filter_by(device_code=code))
        if yb_dev:
            stmt = (
                select(func.sum(YuanbaLabelStats.count))
                .join(YuanbaPhoto, YuanbaLabelStats.photo_id == YuanbaPhoto.id)
                .filter(
                    YuanbaPhoto.device_code == code,
                    YuanbaLabelStats.class_name == label,
                    YuanbaPhoto.crt_time >= start_date
                )
            )
            total = db.scalar(stmt) or 0
            results.append({
                "device_code": code,
                "device_type": "yb",
                "device_name": yb_dev.device_name,
                "total": int(total)
            })
    
    return results

def get_tn_label_trend(
    db: Session,
    device_code: str,
    class_name: str,
    days: int = 30
) -> List[Dict[str, Any]]:
    """
    获取天牛设备指定标签的趋势数据
    """
    from datetime import datetime, timedelta
    from sqlalchemy import func, select, text
    from ..models import Image, TImageLabelStats, TnDevice  # 确保 TnDevice 对应 t_device 表
    
    start_date = datetime.now() - timedelta(days=days)
    
    print(f"【调试】参数: device_code={device_code}, class_name={class_name}, days={days}")
    print(f"【调试】开始日期: {start_date}")
    
    # 1. 先检查设备是否存在（确认表名正确）
    try:
        device = db.scalar(select(TnDevice).filter_by(code=device_code))
        print(f"【调试】设备查询结果: {device}")
        if not device:
            print(f"【警告】设备 {device_code} 不存在")
            # 即使设备不存在也继续查，可能是编码问题
    except Exception as e:
        print(f"【错误】查设备时出错: {e}")
        device = None
    
    # 2. 先看看有没有这个设备的图片（不关联标签，只看图片）
    img_check = db.execute(
        select(func.count(Image.id))
        .filter(Image.image_path.like(f"%{device_code}%"))
    ).scalar()
    print(f"【调试】该设备的图片总数: {img_check}")
    
    # 3. 看看有没有标签统计（不限制日期）
    stats_check = db.execute(
        select(func.count(TImageLabelStats.id))
        .join(Image, TImageLabelStats.image_id == Image.id)
        .filter(Image.image_path.like(f"%{device_code}%"))
        .filter(TImageLabelStats.class_name == class_name)
    ).scalar()
    print(f"【调试】该设备标签{class_name}的统计记录数: {stats_check}")
    
    # 4. 主查询（使用 PostgreSQL 语法）
    stmt = (
        select(
            func.date(Image.time_minute).label("date"),
            func.sum(TImageLabelStats.count).label("count")
        )
        .join(TImageLabelStats, TImageLabelStats.image_id == Image.id)
        .filter(
            Image.image_path.like(f"%{device_code}%"),  # 宽松匹配，包含子串即可
            TImageLabelStats.class_name == class_name,
            Image.time_minute >= start_date
        )
        .group_by(func.date(Image.time_minute))
        .order_by(func.date(Image.time_minute))
    )
    
    # 打印实际执行的 SQL（调试用）
    print(f"【调试】执行的SQL: {stmt.compile(compile_kwargs={'literal_binds': True})}")
    
    rows = db.execute(stmt).all()
    print(f"【调试】查询结果行数: {len(rows)}")
    print(f"【调试】查询结果: {rows}")
    
    return [
        {"date": str(row.date), "count": int(row.count or 0)}
        for row in rows
    ]


def get_all_labels_by_device(
    db: Session,
    device_code: str
) -> List[str]:
    """
    获取设备出现的所有标签类型（用于下拉选择）
    需要区分飞蛾、天牛、源霸三种设备类型
    """
    # 1. 检查是否是飞蛾设备
    fe_dev = db.scalar(select(FeDevice).filter_by(code=device_code))
    if fe_dev:
        # 飞蛾设备：通过 t_moth_day 关联
        stmt = (
            select(distinct(TImageLabelStats.class_name))
            .join(Image, TImageLabelStats.image_id == Image.id)
            .join(DayDesc, Image.id == DayDesc.image_id)
            .join(MothDay, DayDesc.moth_day_id == MothDay.id)
            .filter(MothDay.device_no == device_code)
        )
        return [row[0] for row in db.execute(stmt).all() if row[0]]
    
    # 2. 检查是否是天牛设备
    tn_dev = db.scalar(select(TnDevice).filter_by(code=device_code))
    if tn_dev:
        # 天牛设备：通过 image_path 关联
        stmt = (
            select(distinct(TImageLabelStats.class_name))
            .join(Image, TImageLabelStats.image_id == Image.id)
            .filter(Image.image_path.like(f"/{device_code}/%"))
        )
        return [row[0] for row in db.execute(stmt).all() if row[0]]
    
    # 3. 否则认为是源霸设备
    stmt = (
        select(distinct(YuanbaLabelStats.class_name))
        .join(YuanbaPhoto, YuanbaLabelStats.photo_id == YuanbaPhoto.id)
        .filter(YuanbaPhoto.device_code == device_code)
    )
    return [row[0] for row in db.execute(stmt).all() if row[0]]


# ============================================
# 【新增】设备安装信息 CRUD 函数
# ============================================

def create_device_installation_info(
    db: Session,
    device_code: str,
    install_time: Optional[datetime] = None,
    installer: Optional[str] = None,
    install_location: Optional[str] = None,
    maintenance_date: Optional[datetime] = None,
    remark: Optional[str] = None
) -> DeviceInstallationInfo:
    """
    创建设备安装信息记录
    如果已存在则更新，不存在则创建
    """
    # 检查是否已存在
    existing = db.execute(
        select(DeviceInstallationInfo).filter(DeviceInstallationInfo.device_code == device_code)
    ).scalar_one_or_none()
    
    if existing:
        # 更新现有记录
        if install_time is not None:
            existing.install_time = install_time
        if installer is not None:
            existing.installer = installer
        if install_location is not None:
            existing.install_location = install_location
        if maintenance_date is not None:
            existing.maintenance_date = maintenance_date
        if remark is not None:
            existing.remark = remark
        db.commit()
        return existing
    else:
        # 创建新记录
        info = DeviceInstallationInfo(
            device_code=device_code,
            install_time=install_time,
            installer=installer,
            install_location=install_location,
            maintenance_date=maintenance_date,
            remark=remark
        )
        db.add(info)
        db.flush()
        return info


def get_device_installation_info(
    db: Session,
    device_code: str
) -> Optional[Dict[str, Any]]:
    """
    获取设备安装信息
    返回: {
        "install_time": datetime,
        "installer": str,
        "install_location": str,
        "maintenance_date": datetime,
        "remark": str,
        "created_at": datetime,
        "updated_at": datetime
    } 或 None
    """
    info = db.execute(
        select(DeviceInstallationInfo).filter(DeviceInstallationInfo.device_code == device_code)
    ).scalar_one_or_none()
    
    if not info:
        return None
    
    return {
        "install_time": info.install_time,
        "installer": info.installer,
        "install_location": info.install_location,
        "maintenance_date": info.maintenance_date,
        "remark": info.remark,
        "created_at": info.created_at,
        "updated_at": info.updated_at
    }


def update_device_installation_info(
    db: Session,
    device_code: str,
    install_time: Optional[datetime] = None,
    installer: Optional[str] = None,
    install_location: Optional[str] = None,
    maintenance_date: Optional[datetime] = None,
    remark: Optional[str] = None
) -> DeviceInstallationInfo:
    """
    更新设备安装信息
    不存在会抛出 ValueError
    """
    info = db.execute(
        select(DeviceInstallationInfo).filter(DeviceInstallationInfo.device_code == device_code).with_for_update()
    ).scalar_one_or_none()
    
    if not info:
        raise ValueError(f"设备 {device_code} 的安装信息不存在")
    
    if install_time is not None:
        info.install_time = install_time
    if installer is not None:
        info.installer = installer
    if install_location is not None:
        info.install_location = install_location
    if maintenance_date is not None:
        info.maintenance_date = maintenance_date
    if remark is not None:
        info.remark = remark
    
    db.commit()
    return info


def delete_device_installation_info(db: Session, device_code: str) -> None:
    """
    删除设备安装信息记录（级联删除设备时调用）
    """
    db.execute(
        delete(DeviceInstallationInfo).filter(DeviceInstallationInfo.device_code == device_code)
    )
    
def get_device_with_installation_info(
    db: Session,
    device_code: str,
    device_type: str  # 'tn', 'fe', 'wt', 'yb'
) -> Dict[str, Any]:
    """
    获取设备基本信息 + 安装信息
    device_type: 'tn', 'fe', 'wt', 'yb'
    """
    result = {
        "device_code": device_code,
        "device_type": device_type,
        "basic_info": None,
        "installation_info": None
    }
    
    # 根据类型查询基本信息
    if device_type == "tn":
        device = db.execute(select(TnDevice).filter(TnDevice.code == device_code)).scalar_one_or_none()
        if device:
            result["basic_info"] = {"id": device.id, "name": device.name}
    elif device_type == "fe":
        device = db.execute(select(FeDevice).filter(FeDevice.code == device_code)).scalar_one_or_none()
        if device:
            result["basic_info"] = {"id": device.id, "name": device.name}
    elif device_type == "wt":
        device = db.execute(select(WtDevice).filter(WtDevice.code == device_code)).scalar_one_or_none()
        if device:
            result["basic_info"] = {"id": device.id, "name": device.name}
    elif device_type == "yb":
        config = db.execute(select(DeviceLocalConfig).filter(DeviceLocalConfig.device_code == device_code)).scalar_one_or_none()
        if config:
            yuanba = db.execute(select(YuanbaDevice).filter(YuanbaDevice.device_code == config.device_code)).scalar_one_or_none()
            result["basic_info"] = {
                "id": config.id,
                "custom_name": config.custom_name,
                "position": config.position,
                "status": yuanba.status if yuanba else "off"
            }
    
    # 查询安装信息
    result["installation_info"] = get_device_installation_info(db, device_code)
    
    return result


def get_node_detail_with_devices(
    db: Session, 
    map_node_id: int, 
    include_children: bool = True
) -> Dict[str, Any]:
    """
    获取节点详情（含坐标）及该节点下的所有设备
    
    Args:
        map_node_id: 地图节点ID
        include_children: True=递归获取所有子节点设备, False=仅当前节点直接挂载的设备
    
    返回: {
        "node": {
            "id": 1,
            "name": "江苏省",
            "level": 1,
            "path": "0/1/",
            "coordi": {"lng": 118.8, "lat": 32.1}
        },
        "devices": {
            "tn_device": [{"id": "uuid", "name": "...", "code": "...", "coordi": {...}, "node_path": "0/1/"}], 
            "fe_device": [...],
            "wt_device": [...],
            "yb_device": [...]
        },
        "stats": {
            "total": 10,
            "tn_count": 2,
            "fe_count": 3,
            "wt_count": 1,
            "yb_count": 4
        }
    }
    """
    # 1. 获取当前节点信息
    node = db.execute(
        select(MapNode).filter(MapNode.id == map_node_id)
    ).scalar_one_or_none()
    
    if node is None:
        raise ValueError(f"节点 {map_node_id} 不存在")
    
    # 解析坐标
    node_coordi = None
    if node.coordi:
        try:
            node_coordi = json.loads(node.coordi)
        except:
            node_coordi = node.coordi
    
    result = {
        "node": {
            "id": node.id,
            "name": node.name,
            "level": node.level,
            "path": node.path,
            "coordi": node_coordi
        },
        "devices": {
            "tn_device": [],
            "fe_device": [],
            "wt_device": [],
            "yb_device": []
        },
        "stats": {
            "total": 0,
            "tn_count": 0,
            "fe_count": 0,
            "wt_count": 0,
            "yb_count": 0
        }
    }
    
    # 2. 确定查询范围
    if include_children:
        # 查询该节点及其所有子节点下的叶子节点
        # path 以当前节点 path 开头的都是其后代
        leaves = db.execute(
            select(LeafNode).filter(LeafNode.path.like(f"{node.path}%"))
        ).scalars().all()
    else:
        # 只查询直接挂载在当前节点下的设备
        leaves = db.execute(
            select(LeafNode).filter(LeafNode.path == node.path)
        ).scalars().all()
    
    # 3. 组装设备数据
    for leaf in leaves:
        table = leaf.from_device_table
        dev_id = leaf.device_id
        
        # 解析叶子节点的坐标
        leaf_coordi = None
        if leaf.coordi:
            try:
                leaf_coordi = json.loads(leaf.coordi)
            except:
                leaf_coordi = leaf.coordi
        
        device_data = None
        
        if table == "tn_device":
            dev = db.execute(select(TnDevice).filter(TnDevice.id == dev_id)).scalar_one_or_none()
            if dev:
                device_data = {
                    "id": str(dev.id),
                    "name": dev.name,
                    "code": dev.code,
                    "coordi": leaf_coordi,
                    "node_path": leaf.path  # 标记设备挂载的具体路径
                }
                result["devices"]["tn_device"].append(device_data)
                
        elif table == "fe_device":
            dev = db.execute(select(FeDevice).filter(FeDevice.id == dev_id)).scalar_one_or_none()
            if dev:
                device_data = {
                    "id": str(dev.id),
                    "name": dev.name,
                    "code": dev.code,
                    "coordi": leaf_coordi,
                    "node_path": leaf.path
                }
                result["devices"]["fe_device"].append(device_data)
                
        elif table == "wt_device":
            dev = db.execute(select(WtDevice).filter(WtDevice.id == dev_id)).scalar_one_or_none()
            if dev:
                device_data = {
                    "id": str(dev.id),
                    "name": dev.name,
                    "code": dev.code,
                    "coordi": leaf_coordi,
                    "node_path": leaf.path
                }
                result["devices"]["wt_device"].append(device_data)
                
        elif table == "yb_device":
            dev = db.execute(select(DeviceLocalConfig).filter(DeviceLocalConfig.id == dev_id)).scalar_one_or_none()
            if dev:
                yuanba = db.execute(select(YuanbaDevice).filter(YuanbaDevice.device_code == dev.device_code)).scalar_one_or_none()
                device_name = dev.custom_name or (yuanba.device_name if yuanba else dev.device_code)
                device_data = {
                    "id": str(dev.id),
                    "name": device_name,
                    "code": dev.device_code,
                    "coordi": leaf_coordi,
                    "status": yuanba.status if yuanba else "off",
                    "node_path": leaf.path
                }
                result["devices"]["yb_device"].append(device_data)
    
    # 4. 统计数量
    result["stats"]["tn_count"] = len(result["devices"]["tn_device"])
    result["stats"]["fe_count"] = len(result["devices"]["fe_device"])
    result["stats"]["wt_count"] = len(result["devices"]["wt_device"])
    result["stats"]["yb_count"] = len(result["devices"]["yb_device"])
    result["stats"]["total"] = (
        result["stats"]["tn_count"] + 
        result["stats"]["fe_count"] + 
        result["stats"]["wt_count"] + 
        result["stats"]["yb_count"]
    )
    
    return result


def create_or_update_monitor_config(
    db: Session,
    device_id: str,
    device_type: str,  # 'fe' 或 'tn'
    lure_install_date: datetime,
    lure_valid_days: int = 30,
    alert_threshold: int = 100,
    alert_enabled: bool = True
) -> DeviceMonitorConfig:
    """
    创建设备监控配置，如果已存在则更新
    """
    # 验证设备类型
    if device_type not in ['fe', 'tn']:
        raise ValueError("设备类型必须是 'fe'（飞蛾）或 'tn'（天牛）")
    
    # 检查设备是否存在
    if device_type == 'fe':
        device = db.execute(select(FeDevice).filter(FeDevice.id == device_id)).scalar_one_or_none()
    else:
        device = db.execute(select(TnDevice).filter(TnDevice.id == device_id)).scalar_one_or_none()
    
    if not device:
        raise ValueError(f"{'飞蛾' if device_type == 'fe' else '天牛'}设备 {device_id} 不存在")
    
    # 查询是否已有配置
    config = db.execute(
        select(DeviceMonitorConfig).filter(
            and_(
                DeviceMonitorConfig.device_id == device_id,
                DeviceMonitorConfig.device_type == device_type
            )
        ).with_for_update()
    ).scalar_one_or_none()
    
    if config:
        # 更新现有配置
        config.lure_install_date = lure_install_date
        config.lure_valid_days = lure_valid_days
        config.alert_threshold = alert_threshold
        config.alert_enabled = alert_enabled
    else:
        # 创建新配置
        config = DeviceMonitorConfig(
            device_id=device_id,
            device_type=device_type,
            lure_install_date=lure_install_date,
            lure_valid_days=lure_valid_days,
            alert_threshold=alert_threshold,
            alert_enabled=alert_enabled
        )
        db.add(config)
    
    db.commit()
    db.refresh(config)
    return config


def get_monitor_config(
    db: Session,
    device_id: str,
    device_type: str
) -> Optional[DeviceMonitorConfig]:
    """
    获取设备监控配置
    """
    return db.execute(
        select(DeviceMonitorConfig).filter(
            and_(
                DeviceMonitorConfig.device_id == device_id,
                DeviceMonitorConfig.device_type == device_type
            )
        )
    ).scalar_one_or_none()


def delete_monitor_config(
    db: Session,
    device_id: str,
    device_type: str
) -> bool:
    """
    删除设备监控配置
    """
    result = db.execute(
        delete(DeviceMonitorConfig).filter(
            and_(
                DeviceMonitorConfig.device_id == device_id,
                DeviceMonitorConfig.device_type == device_type
            )
        )
    )
    db.commit()
    return result.rowcount > 0


def get_lure_remaining_days(config: DeviceMonitorConfig) -> int:
    """
    计算诱芯剩余天数（可能为负数，表示已过期）
    """
    if not config:
        return 0
    
    today = date.today()
    install_date = config.lure_install_date.date() if isinstance(config.lure_install_date, datetime) else config.lure_install_date
    elapsed_days = (today - install_date).days
    remaining = config.lure_valid_days - elapsed_days
    return remaining


def check_device_alert_status(
    db: Session,
    device_id: str,
    device_type: str,
    check_date: Optional[date] = None
) -> Dict[str, Any]:
    """
    检查设备警报状态
    返回：{
        "device_id": str,
        "device_type": str,
        "config_exists": bool,
        "alert_enabled": bool,
        "lure_status": {
            "install_date": str,
            "valid_days": int,
            "remaining_days": int,  # 剩余天数，负数为已过期
            "is_expired": bool      # 是否已过期
        },
        "capture_alert": {
            "threshold": int,       # 设定的阈值
            "today_count": int,     # 当日捕捉总数
            "is_alert": bool        # 是否触发警报（超过阈值）
        },
        "has_alert": bool           # 是否有任何警报（诱芯过期或捕捉超标）
    }
    """
    if check_date is None:
        check_date = date.today()
    
    # 获取配置
    config = get_monitor_config(db, device_id, device_type)
    
    if not config:
        return {
            "device_id": device_id,
            "device_type": device_type,
            "config_exists": False,
            "alert_enabled": False,
            "has_alert": False
        }
    
    # 计算诱芯状态
    remaining_days = get_lure_remaining_days(config)
    lure_expired = remaining_days < 0
    
    # 获取当日捕捉数量
    today_count = get_device_daily_capture_count(db, device_id, device_type, check_date)
    
    # 判断是否触发捕捉警报
    capture_alert = config.alert_enabled and today_count > config.alert_threshold
    
    result = {
        "device_id": device_id,
        "device_type": device_type,
        "config_exists": True,
        "alert_enabled": config.alert_enabled,
        "lure_status": {
            "install_date": config.lure_install_date.isoformat() if config.lure_install_date else None,
            "valid_days": config.lure_valid_days,
            "remaining_days": remaining_days,
            "is_expired": lure_expired
        },
        "capture_alert": {
            "threshold": config.alert_threshold,
            "today_count": today_count,
            "is_alert": capture_alert
        },
        "has_alert": lure_expired or capture_alert
    }
    
    return result


def get_device_daily_capture_count(
    db: Session,
    device_id: str,
    device_type: str,
    target_date: date
) -> int:
    """
    获取设备指定日期的捕捉总数（所有标签类型求和）
    """
    # 先获取设备编码
    if device_type == 'fe':
        device = db.execute(select(FeDevice).filter(FeDevice.id == device_id)).scalar_one_or_none()
    else:
        device = db.execute(select(TnDevice).filter(TnDevice.id == device_id)).scalar_one_or_none()
    
    if not device:
        return 0
    
    device_code = device.code
    start_datetime = datetime.combine(target_date, datetime.min.time())
    end_datetime = datetime.combine(target_date, datetime.max.time())
    
    if device_type == 'fe':
        # 飞蛾设备：通过 moth_day -> day_desc -> image -> label_stats
        total = db.scalar(
            select(func.coalesce(func.sum(TImageLabelStats.count), 0))
            .join(Image, TImageLabelStats.image_id == Image.id)
            .join(DayDesc, Image.id == DayDesc.image_id)
            .join(MothDay, DayDesc.moth_day_id == MothDay.id)
            .filter(
                and_(
                    MothDay.device_no == device_code,
                    MothDay.time_hour >= start_datetime,
                    MothDay.time_hour <= end_datetime
                )
            )
        ) or 0
    else:
        # 天牛设备：通过 image_path 关联
        total = db.scalar(
            select(func.coalesce(func.sum(TImageLabelStats.count), 0))
            .join(Image, TImageLabelStats.image_id == Image.id)
            .filter(
                and_(
                    Image.image_path.like(f"/{device_code}/%"),
                    Image.time_minute >= start_datetime,
                    Image.time_minute <= end_datetime
                )
            )
        ) or 0
    
    return int(total)


def batch_check_alerts(
    db: Session,
    device_type: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    批量检查所有设备的警报状态
    可选按设备类型筛选（'fe' 或 'tn'）
    """
    # 查询所有配置
    stmt = select(DeviceMonitorConfig)
    if device_type:
        stmt = stmt.filter(DeviceMonitorConfig.device_type == device_type)
    
    configs = db.execute(stmt).scalars().all()
    
    results = []
    for config in configs:
        try:
            status = check_device_alert_status(
                db, 
                str(config.device_id), 
                config.device_type
            )
            if status["has_alert"]:
                results.append(status)
        except Exception as e:
            # 记录错误但继续处理其他设备
            results.append({
                "device_id": str(config.device_id),
                "device_type": config.device_type,
                "error": str(e),
                "has_alert": True  # 出错时视为警报，确保不被忽略
            })
    
    return results


def get_devices_with_expired_lure(
    db: Session,
    days_threshold: int = 7
) -> List[Dict[str, Any]]:
    """
    获取诱芯即将过期（剩余天数 <= days_threshold）或已过期的设备列表
    """
    configs = db.execute(select(DeviceMonitorConfig)).scalars().all()
    
    expired_devices = []
    today = date.today()
    
    for config in configs:
        remaining = get_lure_remaining_days(config)
        
        if remaining <= days_threshold:
            # 获取设备基本信息
            if config.device_type == 'fe':
                device = db.execute(
                    select(FeDevice).filter(FeDevice.id == config.device_id)
                ).scalar_one_or_none()
            else:
                device = db.execute(
                    select(TnDevice).filter(TnDevice.id == config.device_id)
                ).scalar_one_or_none()
            
            if device:
                expired_devices.append({
                    "device_id": str(config.device_id),
                    "device_type": config.device_type,
                    "device_name": device.name,
                    "device_code": device.code,
                    "lure_install_date": config.lure_install_date.isoformat(),
                    "lure_valid_days": config.lure_valid_days,
                    "remaining_days": remaining,
                    "is_expired": remaining < 0,
                    "is_urgent": 0 <= remaining <= days_threshold  # 即将过期
                })
    
    # 按剩余天数排序（过期的在前，即将过期的在后）
    expired_devices.sort(key=lambda x: x["remaining_days"])
    return expired_devices