import logging
# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

from utils.config import init_config
# 读取全部配置
conf_path = "config.ini"
init_config(conf_path)
logging.info(f"加载配置文件路径: {conf_path}")

# 初始化数据库
from utils.config import cfg
from database.database import setup_database
import psycopg

db_cfg = cfg.database
db_url = f"postgresql+psycopg://{db_cfg['user']}:{db_cfg['password']}@{db_cfg['host']}:{db_cfg['port']}/{db_cfg['dbname']}"
setup_database(db_url)

import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

from service.photo_sync_service import schedule_photo_sync

# 导入路由模块
from routers.general import static as static_router
from routers.general import login as login_router
from routers.admin import user as user_router
from routers.general import device as g_device_router
from routers.admin import device as a_device_router
# 【新增】公告通知路由
from routers.admin import announcement as announcement_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    task = asyncio.create_task(schedule_photo_sync())
    yield
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        pass

app = FastAPI(
    title="昆虫图片处理",
    lifespan=lifespan
)

# CORS 配置
allow_origins = cfg.get_value("cors", "allow_origins", dtype=list)
allow_credentials = cfg.get_value("cors", "allow_credentials", dtype=bool)
allow_methods = cfg.get_value("cors", "allow_methods", dtype=list)
allow_headers = cfg.get_value("cors", "allow_headers", dtype=list)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allow_origins,
    allow_credentials=allow_credentials,
    allow_methods=allow_methods,
    allow_headers=allow_headers,
)

# 添加路由
app.include_router(static_router.router)
app.include_router(login_router.router)
app.include_router(user_router.router)
app.include_router(g_device_router.router)
app.include_router(a_device_router.router)
# 【新增】公告通知路由，前缀为 /admin_user（与 user 路由共用前缀，符合 RESTful 设计）
app.include_router(announcement_router.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=18181)