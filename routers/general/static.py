from pathlib import Path
from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from utils.config import cfg


router = APIRouter(tags=["静态文件接口"])

# 将图片路径挂起
image_path = cfg.get_value("static", "image_path")
STATIC_DIR = Path(image_path)

@router.get("/static/{file_path:path}")
async def serve_static(file_path: str):
    """静态文件服务（支持 CORS）"""
    file_full_path = (STATIC_DIR / file_path).resolve()
    
    # 安全检查
    if not str(file_full_path).startswith(str(STATIC_DIR.resolve())):
        raise HTTPException(403, "非法路径")
    if not file_full_path.exists():
        raise HTTPException(404, "文件不存在")
    
    return FileResponse(file_full_path)
