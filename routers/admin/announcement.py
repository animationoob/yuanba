# routers/admin/announcement.py
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import select, and_, or_, func, literal
from typing import Annotated

from database import get_db
from database.models import User, MapNode, Announcement, AnnouncementRead
from ..oauth import get_current_user

router = APIRouter(prefix="/admin_user", tags=["公告通知系统"])


# ==================== Pydantic 模型 ====================

class AnnouncementCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)
    target_node_id: Optional[int] = Field(None, description="接收节点ID，null表示全局")
    priority: str = Field(default="normal", pattern="^(normal|urgent|system)$")
    expires_at: Optional[datetime] = None


class AnnouncementOut(BaseModel):
    id: str
    title: str
    content: str
    sender_name: Optional[str]
    priority: str
    created_at: datetime
    is_read: bool
    read_at: Optional[datetime] = None


# ==================== 辅助函数 ====================

def get_user_node_path(db: Session, user: User) -> str:
    """获取用户所在节点的path"""
    if user.authority == "1":
        return "/"
    
    node_id = int(user.authority)
    node = db.execute(select(MapNode).filter(MapNode.id == node_id)).scalar_one_or_none()
    return node.path if node else "/"


def check_send_permission(sender: User, target_node_id: Optional[int], db: Session) -> str:
    """
    检查发送权限，返回目标节点的path
    """
    if sender.authority == "1":
        if target_node_id is None:
            return "/"
        node = db.execute(select(MapNode).filter(MapNode.id == target_node_id)).scalar_one_or_none()
        if not node:
            raise ValueError("目标节点不存在")
        return node.path
    
    # 普通用户
    sender_node_id = int(sender.authority)
    sender_node = db.execute(select(MapNode).filter(MapNode.id == sender_node_id)).scalar_one_or_none()
    
    if not sender_node:
        raise ValueError("用户节点信息异常")
    
    if target_node_id is None:
        raise ValueError("普通用户必须指定发送目标节点")
    
    if target_node_id == sender_node_id:
        return sender_node.path
    
    # 检查target是否是sender的子节点
    target_node = db.execute(select(MapNode).filter(MapNode.id == target_node_id)).scalar_one_or_none()
    if not target_node:
        raise ValueError("目标节点不存在")
    
    if not target_node.path.startswith(sender_node.path):
        raise ValueError("只能发送给下级节点")
    
    return target_node.path


# ==================== API 接口 ====================

@router.post("/announcements")
async def create_announcement(
    body: AnnouncementCreate,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """发布公告"""
    try:
        target_path = check_send_permission(current_user, body.target_node_id, db)
        
        announcement = Announcement(
            title=body.title,
            content=body.content,
            sender_id=current_user.id,
            sender_name=current_user.name,
            target_node_path=target_path,
            priority=body.priority,
            expires_at=body.expires_at
        )
        
        db.add(announcement)
        db.commit()
        db.refresh(announcement)
        
        return {
            "code": 0,
            "msg": "公告发布成功",
            "data": {"id": str(announcement.id)}
        }
        
    except ValueError as e:
        raise HTTPException(status_code=403, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"发布失败: {e}")


@router.get("/announcements")
async def list_announcements(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    unread_only: bool = Query(False)
):
    """获取公告列表"""
    try:
        user_path = get_user_node_path(db, current_user)
        
        # 基础查询：可见的公告（路径匹配）
        base_query = select(Announcement).where(
            and_(
                Announcement.status == 'active',
                or_(
                    Announcement.target_node_path == "/",
                    literal(user_path).like(Announcement.target_node_path + '%')
                ),
                or_(
                    Announcement.expires_at.is_(None),
                    Announcement.expires_at > datetime.now()
                )
            )
        )
        
        # 统计未读数（用于返回）
        unread_subquery = select(AnnouncementRead.announcement_id).where(
            and_(
                AnnouncementRead.user_id == current_user.id,
                AnnouncementRead.is_read == True  # 已改：原来是 1
            )
        )
        
        unread_count = db.execute(
            select(func.count(Announcement.id)).where(
                and_(
                    Announcement.status == 'active',
                    or_(Announcement.target_node_path == "/", literal(user_path).like(Announcement.target_node_path + '%')),
                    or_(Announcement.expires_at.is_(None), Announcement.expires_at > datetime.now()),
                    ~Announcement.id.in_(unread_subquery)
                )
            )
        ).scalar()
        
        # 主查询：联表获取已读状态
        from sqlalchemy.orm import aliased
        read_alias = aliased(AnnouncementRead)
        
        query = base_query.outerjoin(
            read_alias,
            and_(Announcement.id == read_alias.announcement_id, read_alias.user_id == current_user.id)
        ).add_columns(
            read_alias.is_read,
            read_alias.read_at
        ).order_by(Announcement.created_at.desc())
        
        if unread_only:
            query = query.where(read_alias.is_read.is_(None) | (read_alias.is_read == False))
        
        # 分页
        total = db.execute(base_query.with_only_columns(func.count(Announcement.id))).scalar()
        items = db.execute(query.offset((page-1)*page_size).limit(page_size)).all()
        
        results = []
        for item in items:
            ann = item[0]
            results.append({
                "id": str(ann.id),
                "title": ann.title,
                "content": ann.content[:100] + "..." if len(ann.content) > 100 else ann.content,
                "sender_name": ann.sender_name,
                "priority": ann.priority,
                "created_at": ann.created_at.isoformat() if ann.created_at else None,
                "is_read": bool(item.is_read) if item.is_read else False,
                "read_at": item.read_at.isoformat() if item.read_at else None
            })
        
        return {
            "code": 0,
            "msg": "ok",
            "data": {
                "items": results,
                "total": total,
                "unread_count": unread_count
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取列表失败: {e}")


@router.get("/announcements/{announcement_id}")
async def get_announcement_detail(
    announcement_id: str,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """获取公告详情，同时标记为已读"""
    try:
        user_path = get_user_node_path(db, current_user)
        
        announcement = db.execute(
            select(Announcement).filter(Announcement.id == announcement_id)
        ).scalar_one_or_none()
        
        if not announcement:
            raise HTTPException(status_code=404, detail="公告不存在")
        
        # 检查权限
        if announcement.target_node_path != "/" and not user_path.startswith(announcement.target_node_path):
            raise HTTPException(status_code=403, detail="无权限查看此公告")
        
        # 检查是否过期
        if announcement.expires_at and announcement.expires_at < datetime.now():
            raise HTTPException(status_code=404, detail="公告已过期")
        
        # 自动标记为已读
        read_record = db.execute(
            select(AnnouncementRead).where(
                and_(
                    AnnouncementRead.announcement_id == announcement_id,
                    AnnouncementRead.user_id == current_user.id
                )
            )
        ).scalar_one_or_none()
        
        if not read_record:
            read_record = AnnouncementRead(
                announcement_id=announcement_id,
                user_id=current_user.id,
                is_read=True,  # 已改：原来是 1
                read_at=datetime.now()
            )
            db.add(read_record)
            db.commit()
        elif not read_record.is_read:
            read_record.is_read = True
            read_record.read_at = datetime.now()
            db.commit()
        
        return {
            "code": 0,
            "msg": "ok",
            "data": {
                "id": str(announcement.id),
                "title": announcement.title,
                "content": announcement.content,
                "sender_id": str(announcement.sender_id),
                "sender_name": announcement.sender_name,
                "priority": announcement.priority,
                "status": announcement.status,
                "created_at": announcement.created_at.isoformat() if announcement.created_at else None,
                "expires_at": announcement.expires_at.isoformat() if announcement.expires_at else None,
                "is_read": True,
                "read_at": read_record.read_at.isoformat() if read_record.read_at else None
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取详情失败: {e}")


@router.post("/announcements/{announcement_id}/read")
async def mark_as_read(
    announcement_id: str,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """手动标记为已读"""
    try:
        read_record = db.execute(
            select(AnnouncementRead).where(
                and_(
                    AnnouncementRead.announcement_id == announcement_id,
                    AnnouncementRead.user_id == current_user.id
                )
            )
        ).scalar_one_or_none()
        
        if not read_record:
            read_record = AnnouncementRead(
                announcement_id=announcement_id,
                user_id=current_user.id,
                is_read=True,  # 已改：原来是 1
                read_at=datetime.now()
            )
            db.add(read_record)
        else:
            read_record.is_read = True  # 已改：原来是 1
            read_record.read_at = datetime.now()
        
        db.commit()
        return {"code": 0, "msg": "已标记为已读"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"标记失败: {e}")


@router.get("/announcements/unread/count")
async def get_unread_count(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """获取未读数量"""
    try:
        user_path = get_user_node_path(db, current_user)
        
        # 已读ID列表
        read_subquery = select(AnnouncementRead.announcement_id).where(
            AnnouncementRead.user_id == current_user.id,
            AnnouncementRead.is_read == True  # 已改：原来是 1
        )
        
        count = db.execute(
            select(func.count(Announcement.id)).where(
                and_(
                    Announcement.status == 'active',
                    or_(Announcement.target_node_path == "/", literal(user_path).like(Announcement.target_node_path + '%')),
                    or_(Announcement.expires_at.is_(None), Announcement.expires_at > datetime.now()),
                    ~Announcement.id.in_(read_subquery)
                )
            )
        ).scalar()
        
        return {"code": 0, "msg": "ok", "data": {"count": count}}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取失败: {e}")


@router.delete("/announcements/{announcement_id}")
async def delete_announcement(
    announcement_id: str,
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)]
):
    """删除公告"""
    try:
        announcement = db.execute(
            select(Announcement).filter(Announcement.id == announcement_id)
        ).scalar_one_or_none()
        
        if not announcement:
            raise HTTPException(status_code=404, detail="公告不存在")
        
        # 权限检查：仅发送者或超级管理员可删除
        if current_user.authority != "1" and announcement.sender_id != current_user.id:
            raise HTTPException(status_code=403, detail="无权限删除此公告")
        
        db.delete(announcement)
        db.commit()
        
        return {"code": 0, "msg": "删除成功"}
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除失败: {e}")