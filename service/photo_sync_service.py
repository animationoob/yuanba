# services/photo_sync_service.py
import os
import requests
import logging
import asyncio
from datetime import datetime
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import select, and_

from database.database import SessionLocal
from database.models import YuanbaPhoto, DeviceLocalConfig

logger = logging.getLogger(__name__)

# 配置
YUANBA_API_BASE = "http://221.226.189.70:18180"
DETECTION_SERVICE_URL = "http://localhost:8000/detect"  # 识别端地址
PHOTO_STORAGE_PATH = "C:/Users/610/Desktop/yuanba/client/static/images/yuanbadevice"
SYNC_INTERVAL = 7200  # 10分钟（秒）

class PhotoSyncService:
    """照片同步服务"""
    
    def __init__(self, db: Session):
        self.db = db
        self.detection_url = DETECTION_SERVICE_URL
    
    def sync_device_photos(self, device_code: str):
        """同步单个设备的照片（增量）"""
        page = 1
        new_photos = []
        
        while True:
            try:
                resp = requests.get(
                    f"{YUANBA_API_BASE}/api/yuanba/photos",
                    params={"code": device_code, "page": page, "size": 20},
                    timeout=30
                )
                data = resp.json()
                
                if not data.get('success') or not data['data'].get('imgList'):
                    break
                
                records = data['data']['imgList']['records']
                if not records:
                    break
                
                for photo_info in records:
                    img_name = photo_info['imgName']
                    
                    # 检查是否已存在
                    existing = self.db.execute(
                        select(YuanbaPhoto).filter(
                            and_(
                                YuanbaPhoto.device_code == device_code,
                                YuanbaPhoto.img_name == img_name
                            )
                        )
                    ).scalar_one_or_none()
                    
                    if existing:
                        logger.info(f"照片 {img_name} 已存在，停止同步")
                        # 注意：这里不需要commit，因为没修改数据
                        return new_photos
                    
                    # 下载并保存
                    try:
                        local_path = self._download_photo(
                            device_code, img_name, photo_info['imgPath']
                        )
                        
                        photo_record = YuanbaPhoto(
                            device_code=device_code,
                            img_name=img_name,
                            source_url=photo_info['imgPath'],
                            local_path=local_path,
                            crt_time=photo_info['crtTime'],
                            status='pending'
                        )
                        self.db.add(photo_record)
                        self.db.flush()  # 获取ID
                        
                        # ===== 关键修复：先提交，再通知 =====
                        self.db.commit()
                        logger.info(f"照片 {img_name} 已写入数据库，ID: {photo_record.id}")
                        
                        # 通知识别端（现在识别端一定能查到记录了）
                        self._notify_detection_service(photo_record)
                        
                        new_photos.append(photo_record)
                        
                    except Exception as e:
                        logger.error(f"处理照片 {img_name} 失败: {e}")
                        self.db.rollback()  # 出错回滚
                        continue
                
                if len(records) < 20:
                    break
                page += 1
                
            except Exception as e:
                logger.error(f"获取照片列表失败: {e}")
                break
        
        # 循环外的commit不再需要（每张已单独commit），但保留以防万一
        try:
            self.db.commit()
        except:
            pass
            
        logger.info(f"设备 {device_code} 同步完成，新增 {len(new_photos)} 张照片")
        return new_photos
    
    def _download_photo(self, device_code: str, img_name: str, url: str) -> str:
        """下载照片到本地"""
        try:
            date_str = f"{img_name[4:8]}-{img_name[8:10]}-{img_name[10:12]}"
        except:
            date_str = datetime.now().strftime("%Y-%m-%d")
        
        save_dir = os.path.join(PHOTO_STORAGE_PATH, device_code, date_str)
        os.makedirs(save_dir, exist_ok=True)
        
        local_path = os.path.join(save_dir, img_name)
        
        resp = requests.get(url, timeout=60)
        resp.raise_for_status()
        
        with open(local_path, 'wb') as f:
            f.write(resp.content)
        
        logger.info(f"照片已下载: {local_path}")
        return local_path
    
    def _notify_detection_service(self, photo: YuanbaPhoto):
        """通知识别端"""
        try:
            payload = {
                "photo_id": str(photo.id),
                "local_path": photo.local_path,
                "device_code": photo.device_code
            }
            resp = requests.post(self.detection_url, json=payload, timeout=10)
            resp.raise_for_status()
            logger.info(f"✅ 已通知识别端处理照片 {photo.img_name}")
        except Exception as e:
            logger.error(f"❌ 通知识别端失败: {e}")
            # 通知失败不影响同步流程，记录错误即可

    def sync_all_devices(self):
        """同步所有已接入的源霸设备"""
        devices = self.db.execute(
            select(DeviceLocalConfig.device_code)
        ).scalars().all()
        
        results = {}
        for device_code in devices:
            try:
                photos = self.sync_device_photos(device_code)
                results[device_code] = len(photos)
            except Exception as e:
                logger.error(f"同步设备 {device_code} 失败: {e}")
                results[device_code] = -1
        
        return results


def run_photo_sync():
    """供定时任务调用的入口（同步阻塞函数）"""
    db = SessionLocal()
    try:
        service = PhotoSyncService(db)
        return service.sync_all_devices()
    finally:
        db.close()


# ==================== 新增的定时任务函数 ====================
async def schedule_photo_sync():
    """
    定时获取照片，每十分钟执行一次
    在 main.py 中通过 asyncio.create_task(schedule_photo_sync()) 启动
    """
    # 首次启动等待30秒，确保数据库等依赖就绪
    await asyncio.sleep(30)
    logger.info("【照片同步】定时任务已启动，每10分钟执行一次")
    
    while True:
        try:
            logger.info("=" * 50)
            logger.info("【照片同步】开始执行同步...")
            
            # 在线程中运行同步（避免阻塞事件循环）
            result = await asyncio.to_thread(run_photo_sync)
            
            logger.info(f"【照片同步】完成，结果: {result}")
            logger.info("=" * 50)
            
        except Exception as e:
            logger.error(f"【照片同步】执行异常: {e}")
        
        # 等待10分钟
        await asyncio.sleep(SYNC_INTERVAL)