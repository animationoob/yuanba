import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Text, DateTime,
    ForeignKey, Numeric,JSON, Boolean
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

# -------------------- 业务表 --------------------

class MothDay(Base):
    """白蛾天表（按天存储设备基础信息）"""
    __tablename__ = "t_moth_day"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    time_hour = Column(DateTime, nullable=False,
                       server_default="date_trunc('hour', now())")
    device_no = Column(String(32), nullable=False)

    hours = relationship("MothHour", back_populates="moth_day", cascade="all, delete-orphan")
    day_desc = relationship("DayDesc", uselist=False, back_populates="moth_day")


class MothHour(Base):
    """白蛾小时表（按小时存储脉冲/温湿度数据）"""
    __tablename__ = "t_moth_hour"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    count = Column(Integer, nullable=False)
    time_minute = Column(DateTime, nullable=False,
                         server_default="date_trunc('minute', now())")
    temperature = Column(Numeric(5, 2), nullable=False)
    humidity = Column(Numeric(5, 2), nullable=False)
    moth_day_id = Column(UUID(as_uuid=True),
                         ForeignKey("t_moth_day.id", ondelete="RESTRICT"),
                         nullable=False)

    moth_day = relationship("MothDay", back_populates="hours")


class Image(Base):
    """图片表（存储设备上传的图片路径）"""
    __tablename__ = "t_image"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    time_minute = Column(DateTime, nullable=False,
                         server_default="date_trunc('minute', now())")
    image_path = Column(String(255), nullable=False)

    desc = relationship("ImageDesc", uselist=False, back_populates="image", cascade="all, delete-orphan")
    day_desc = relationship("DayDesc", uselist=False, back_populates="image")


class ImageDesc(Base):
    """图描述表（存储YOLO处理图片的结果）"""
    __tablename__ = "t_image_desc"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    quantity = Column(Integer, nullable=False)
    box_coords = Column(Text, nullable=False)
    image_id = Column(UUID(as_uuid=True),
                      ForeignKey("t_image.id", ondelete="RESTRICT"),
                      nullable=False, unique=True)

    image = relationship("Image", back_populates="desc")


class DayDesc(Base):
    """天描述表（汇总每天的所有核心数据）"""
    __tablename__ = "t_day_desc"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    max_temp = Column(Numeric(5, 2), nullable=False)
    min_temp = Column(Numeric(5, 2), nullable=False)
    avg_temp = Column(Numeric(5, 2), nullable=False)
    max_humidity = Column(Numeric(5, 2), nullable=False)
    min_humidity = Column(Numeric(5, 2), nullable=False)
    avg_humidity = Column(Numeric(5, 2), nullable=False)
    image_id = Column(UUID(as_uuid=True),
                      ForeignKey("t_image.id", ondelete="RESTRICT"),
                      nullable=False, unique=True)
    moth_day_id = Column(UUID(as_uuid=True),
                         ForeignKey("t_moth_day.id", ondelete="RESTRICT"),
                         nullable=False, unique=True)

    image = relationship("Image", back_populates="day_desc")
    moth_day = relationship("MothDay", back_populates="day_desc")


# -------------------- 设备/地图/用户表 --------------------

class TnDevice(Base):
    """天牛设备表"""
    __tablename__ = "tn_device"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    code = Column(String(64), nullable=False)
    name = Column(String(128), nullable=False)


class FeDevice(Base):
    """飞蛾设备表"""
    __tablename__ = "fe_device"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    code = Column(String(64), nullable=False)
    name = Column(String(128), nullable=False)


class WtDevice(Base):
    """天气设备表"""
    __tablename__ = "wt_device"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    code = Column(String(64), nullable=False)
    name = Column(String(128), nullable=False)
    from_id = Column(UUID(as_uuid=True), nullable=False)


class MapNode(Base):
    """地图节点层级表"""
    __tablename__ = "map_node"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(128), nullable=False)
    coordi = Column(Text, nullable=False)
    level = Column(Integer, nullable=False)
    path = Column(Text, nullable=False)


class LeafNode(Base):
    """叶子节点（挂接设备）"""
    __tablename__ = "leaf_node"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    path = Column(Text, nullable=False)
    coordi = Column(Text, nullable=False)
    device_id = Column(UUID(as_uuid=True), nullable=False)
    from_device_table = Column(Text, nullable=False)


class User(Base):
    """用户表"""
    __tablename__ = "userxx"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    name = Column(String(64), nullable=False, unique=True)
    password = Column(Text, nullable=False)
    authority = Column(Text, nullable=False)


class WeatherDevice(Base):
    """气象设备表（配置 + 在线状态）"""
    __tablename__ = "t_weather_device"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    device_id = Column(String(10), nullable=False, unique=True)
    query_interval = Column(Integer, nullable=False, server_default="60")
    is_blacklisted = Column(Integer, nullable=False, server_default="0")  # BOOLEAN用Integer
    is_online = Column(Integer, nullable=False, server_default="0")
    last_seen = Column(DateTime, nullable=True)
    client_ip = Column(String(45), nullable=True)  # INET类型映射为String
    client_port = Column(Integer, nullable=True)
    created_at = Column(DateTime, nullable=False, server_default="CURRENT_TIMESTAMP")
    updated_at = Column(DateTime, nullable=False, server_default="CURRENT_TIMESTAMP")


class WeatherData(Base):
    """气象数据表（只存有效业务数据）"""
    __tablename__ = "t_weather_data"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    device_id = Column(String(10), nullable=False)
    raw_data = Column(Text, nullable=True)  # BYTEA映射为Text或LargeBinary
    
    wind_direction = Column(Numeric, nullable=True)
    wind_speed = Column(Numeric, nullable=True)
    temperature = Column(Numeric, nullable=True)
    humidity = Column(Numeric, nullable=True)
    pressure = Column(Numeric, nullable=True)
    light_intensity = Column(Numeric, nullable=True)
    rainfall = Column(Numeric, nullable=True)
    pm25 = Column(Numeric, nullable=True)
    pm10 = Column(Numeric, nullable=True)
    o2_concentration = Column(Numeric, nullable=True)
    co2_concentration = Column(Numeric, nullable=True)
    
    data_type = Column(String(20), nullable=True)
    created_at = Column(DateTime, nullable=False, server_default="CURRENT_TIMESTAMP")
    
class DeviceLocalConfig(Base):
    """设备本地配置表"""
    __tablename__ = "device_local_config"

    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    device_code = Column(String(100), unique=True, nullable=False)
    custom_name = Column(String(128))           # 可修改的名称
    position = Column(String(255))              # 位置描述  
    coordi = Column(JSON)                       # 坐标JSON
    created_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    updated_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")

class YuanbaDevice(Base):
    """源霸同步设备表（原始数据，由Python脚本自动同步，只读）"""
    __tablename__ = "yuanba_devices"
    
    device_code = Column(String(100), primary_key=True)  # 设备编码（主键）
    device_name = Column(String(255))                    # 设备名称
    status = Column(String(20))                          # on/off
    created_at = Column(DateTime)                        # 首次同步时间
    updated_at = Column(DateTime)                        # 最后更新时间
    
    
class YuanbaPhoto(Base):
    """源霸设备照片表（存储同步的每张照片）"""
    __tablename__ = "yuanba_photos"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    device_code = Column(String(100), nullable=False, index=True)  # 关联设备
    img_name = Column(String(255), nullable=False)                 # 照片文件名
    source_url = Column(Text)                                      # 源霸原始URL
    local_path = Column(Text, nullable=False)                      # 本地存储路径
    crt_time = Column(DateTime)                                    # 照片拍摄时间
    status = Column(String(20), default='pending')                 # pending/completed/failed
    created_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    updated_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    
    # 关联识别结果（可选，方便查询）
    detection = relationship("YuanbaPhotoDetection", uselist=False, back_populates="photo", cascade="all, delete-orphan")


class YuanbaPhotoDetection(Base):
    """源霸照片识别结果表（YOLO检测框）"""
    __tablename__ = "yuanba_photo_detections"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    photo_id = Column(UUID(as_uuid=True), ForeignKey("yuanba_photos.id", ondelete="CASCADE"), nullable=False, unique=True)
    box_coords = Column(JSON)                                      # 识别框JSON字符串
    status = Column(String(20), default='pending')                 # pending/success/failed
    error_msg = Column(Text)                                       # 失败原因
    created_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    updated_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    
    # 关联照片
    photo = relationship("YuanbaPhoto", back_populates="detection")
    
class YuanbaLabelStats(Base):
    """源霸照片标签统计表（由触发器自动维护）"""
    __tablename__ = "yuanba_label_stats"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    photo_id = Column(UUID(as_uuid=True), ForeignKey("yuanba_photos.id", ondelete="CASCADE"), nullable=False)
    class_name = Column(String(50), nullable=False)
    count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    
    # 关联照片（可选）
    photo = relationship("YuanbaPhoto", backref="label_stats")


class TImageLabelStats(Base):
    """飞蛾/天牛照片标签统计表（由触发器自动维护）"""
    __tablename__ = "t_image_label_stats"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    image_id = Column(UUID(as_uuid=True), ForeignKey("t_image.id", ondelete="CASCADE"), nullable=False)
    class_name = Column(String(50), nullable=False)
    count = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    
    # 关联图片（可选）
    image = relationship("Image", backref="label_stats")
    
    
class DeviceInstallationInfo(Base):
    """设备安装信息表"""
    __tablename__ = "device_installation_info"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    device_code = Column(String(64), nullable=False, unique=True)
    install_time = Column(DateTime, nullable=True)
    installer = Column(String(128), nullable=True)
    install_location = Column(String(255), nullable=True)
    maintenance_date = Column(DateTime, nullable=True)
    remark = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    updated_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    
    
# 在 models.py 末尾添加以下类

class Announcement(Base):
    """公告通知主表"""
    __tablename__ = "announcements"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    sender_id = Column(UUID(as_uuid=True), ForeignKey("userxx.id", ondelete="CASCADE"), nullable=False)
    sender_name = Column(String(64), nullable=True)  # 冗余存储，避免联表查询
    target_node_path = Column(String(500), nullable=False, default="/")
    priority = Column(String(20), nullable=False, default="normal")  # normal/urgent/system
    status = Column(String(20), nullable=False, default="active")    # active/archived
    created_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    expires_at = Column(DateTime, nullable=True)
    
    # 关联发送者（可选）
    sender = relationship("User", backref="announcements")


class AnnouncementRead(Base):
    """公告阅读状态表"""
    __tablename__ = "announcement_reads"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    announcement_id = Column(UUID(as_uuid=True), ForeignKey("announcements.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("userxx.id", ondelete="CASCADE"), nullable=False)
    read_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    is_read = Column(Boolean, nullable=False, default=0)  # 0=未读, 1=已读
    
    # 关联
    announcement = relationship("Announcement", backref="reads")
    user = relationship("User", backref="announcement_reads")
    
    __table_args__ = (
        # 联合唯一约束：一个用户对一条公告只有一条阅读记录
        {'sqlite_autoincrement': True},  # 如果使用sqlite需要这行，PostgreSQL不需要
    )
    
class DeviceMonitorConfig(Base):
    """设备监控配置表（诱芯时长、捕捉警报）"""
    __tablename__ = "device_monitor_config"
    
    id = Column(UUID(as_uuid=True), primary_key=True, server_default="gen_random_uuid()")
    device_id = Column(UUID(as_uuid=True), nullable=False)
    device_type = Column(String(10), nullable=False)  # 'fe' 或 'tn'
    lure_install_date = Column(DateTime, nullable=False)  # 诱芯安装日期
    lure_valid_days = Column(Integer, nullable=False, default=30)  # 有效天数
    alert_threshold = Column(Integer, nullable=False, default=100)  # 警报阈值
    alert_enabled = Column(Boolean, nullable=False, default=True)  # 是否启用
    created_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    updated_at = Column(DateTime, server_default="CURRENT_TIMESTAMP")
    
    __table_args__ = (
        # 联合唯一约束：一个设备只能有一条配置
        {'extend_existing': True},
    )
    
    
