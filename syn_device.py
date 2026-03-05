#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
源霸设备同步脚本（立即执行版）
"""

import requests
import psycopg2
import logging
import sys
from datetime import datetime
from typing import List, Dict, Optional

# ==================== 配置区域（按需修改） ====================
API_BASE_URL = "http://221.226.189.70:18180"
API_ENDPOINT = "/api/yuanba/devices"

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "mandev",
    "user": "lyl",
    "password": "lyl123.cn"
}

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


# ==================== 数据库操作类 ====================
class DatabaseManager:
    def __init__(self, config: dict):
        self.config = config
        self.conn = None
        self.cursor = None

    def connect(self):
        try:
            self.conn = psycopg2.connect(**self.config)
            self.cursor = self.conn.cursor()
            logger.info("✓ 数据库连接成功")
            return True
        except Exception as e:
            logger.error(f"✗ 数据库连接失败: {e}")
            return False

    def close(self):
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
            logger.info("数据库连接已关闭")

    def upsert_device(self, device_code: str, device_name: str, status: str):
        """插入或更新设备信息"""
        sql = """
        INSERT INTO yuanba_devices (device_code, device_name, status, created_at, updated_at)
        VALUES (%s, %s, %s, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
        ON CONFLICT (device_code) 
        DO UPDATE SET 
            device_name = EXCLUDED.device_name,
            status = EXCLUDED.status,
            updated_at = CURRENT_TIMESTAMP
        WHERE yuanba_devices.device_name IS DISTINCT FROM EXCLUDED.device_name
           OR yuanba_devices.status IS DISTINCT FROM EXCLUDED.status;
        """
        try:
            self.cursor.execute(sql, (device_code, device_name, status))
            self.conn.commit()
            return True
        except Exception as e:
            logger.error(f"✗ 同步失败 [{device_code}]: {e}")
            self.conn.rollback()
            return False

    def get_stats(self) -> Dict:
        """获取统计信息"""
        try:
            self.cursor.execute("""
                SELECT 
                    COUNT(*) as total,
                    COUNT(CASE WHEN status = 'on' THEN 1 END) as online,
                    COUNT(CASE WHEN status = 'off' THEN 1 END) as offline
                FROM yuanba_devices
            """)
            row = self.cursor.fetchone()
            return {"total": row[0], "online": row[1], "offline": row[2]}
        except Exception as e:
            logger.error(f"获取统计失败: {e}")
            return {"total": 0, "online": 0, "offline": 0}


# ==================== API客户端 ====================
class YuanbaAPIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.session.headers.update({
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        })

    def get_all_devices(self) -> List[Dict]:
        """自动翻页获取全部设备"""
        all_devices = []
        page = 0
        page_size = 50

        logger.info("开始从API获取设备数据...")

        while True:
            url = f"{self.base_url}{API_ENDPOINT}"
            params = {"page": page, "size": page_size}

            try:
                response = self.session.get(url, params=params, timeout=30)
                response.raise_for_status()
                data = response.json()

                if not data.get('success'):
                    logger.error(f"API错误: {data.get('errorMsg', '未知错误')}")
                    break

                devices = data.get('data', {}).get('deviceList', [])

                if not devices:
                    break

                for device in devices:
                    all_devices.append({
                        'deviceCode': device.get('deviceCode'),
                        'deviceName': device.get('deviceName'),
                        'status': device.get('status')
                    })

                logger.info(f"  第{page + 1}页: {len(devices)}条 (累计{len(all_devices)}条)")

                if len(devices) < page_size:
                    break
                page += 1

            except Exception as e:
                logger.error(f"请求失败: {e}")
                break

        return all_devices


# ==================== 主逻辑 ====================
def main():
    logger.info("=" * 50)
    logger.info("源霸设备同步工具")
    logger.info(f"开始时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 50)

    # 连接数据库
    db = DatabaseManager(DB_CONFIG)
    if not db.connect():
        sys.exit(1)

    try:
        # 获取API数据
        client = YuanbaAPIClient(API_BASE_URL)
        devices = client.get_all_devices()

        if not devices:
            logger.warning("未获取到任何设备")
            return

        logger.info(f"获取完成，共{len(devices)}台设备，开始写入数据库...")

        # 同步到数据库
        success = failed = 0
        for device in devices:
            code = device.get('deviceCode')
            if not code:
                continue

            if db.upsert_device(code, device.get('deviceName', ''), device.get('status', 'off')):
                success += 1
            else:
                failed += 1

        # 显示结果
        stats = db.get_stats()
        logger.info("=" * 50)
        logger.info("同步完成!")
        logger.info(f"  本次同步: {success}成功 / {failed}失败")
        logger.info(f"  数据库统计: 共{stats['total']}台 (在线:{stats['online']} 离线:{stats['offline']})")
        logger.info("=" * 50)

    except Exception as e:
        logger.error(f"同步异常: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    main()