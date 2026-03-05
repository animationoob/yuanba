-- 创建源霸设备同步表
CREATE TABLE yuanba_devices (
    id SERIAL PRIMARY KEY,
    device_code VARCHAR(100) UNIQUE NOT NULL,  -- 设备编码（唯一标识）
    device_name VARCHAR(255),                  -- 设备名称
    status VARCHAR(20),                        -- 状态：on/off
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- 首次同步时间
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP   -- 最后更新时间
);

-- 创建索引提高查询效率
CREATE INDEX idx_yuanba_devices_code ON yuanba_devices(device_code);
CREATE INDEX idx_yuanba_devices_status ON yuanba_devices(status);

-- 添加注释
COMMENT ON TABLE yuanba_devices IS '源霸农林设备同步表';
COMMENT ON COLUMN yuanba_devices.device_code IS '设备唯一编码';
COMMENT ON COLUMN yuanba_devices.device_name IS '设备名称';
COMMENT ON COLUMN yuanba_devices.status IS '设备状态：on-在线，off-离线';

-- 启用UUID扩展
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- 创建设备本地配置表（坐标用JSON数组存储）
CREATE TABLE device_local_config (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_code VARCHAR(100) UNIQUE NOT NULL,
    custom_name VARCHAR(255),          -- 可修改的设备名称
    position VARCHAR(255),             -- 位置描述（如"中国深圳"）
    coordi JSONB,                      -- 坐标：[经度, 纬度] 或 [纬度, 经度]，看你前端习惯
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- 外键关联
    CONSTRAINT fk_device_code 
        FOREIGN KEY (device_code) 
        REFERENCES yuanba_devices(device_code)
        ON DELETE CASCADE
);

-- 索引
CREATE INDEX idx_device_local_code ON device_local_config(device_code);

-- 自动更新时间触发器
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_device_local_config_updated_at
    BEFORE UPDATE ON device_local_config
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();


-- ============================================
-- 删除旧表（如果存在）
-- ============================================
DROP TABLE IF EXISTS yuanba_photo_detections CASCADE;
DROP TABLE IF EXISTS yuanba_photos CASCADE;

-- ============================================
-- 照片主表（下载到本地）
-- ============================================
CREATE TABLE yuanba_photos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_code VARCHAR(100) NOT NULL,           -- 关联设备
    img_name VARCHAR(255) NOT NULL,              -- 照片文件名
    source_url TEXT,                             -- 源霸原始URL（备用）
    local_path TEXT NOT NULL,                    -- 本地存储路径
    crt_time TIMESTAMP,                          -- 照片拍摄时间
    
    -- 处理状态
    status VARCHAR(20) DEFAULT 'pending',        -- pending(待识别)/completed(已完成)/failed(失败)
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(device_code, img_name)                -- 去重：同设备同文件名只存一次
);

-- 索引
CREATE INDEX idx_yb_photos_device ON yuanba_photos(device_code);
CREATE INDEX idx_yb_photos_time ON yuanba_photos(crt_time DESC);
CREATE INDEX idx_yb_photos_status ON yuanba_photos(status);


-- ============================================
-- 识别结果表（YOLO检测框）
-- ============================================
CREATE TABLE yuanba_photo_detections (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    photo_id UUID NOT NULL REFERENCES yuanba_photos(id) ON DELETE CASCADE,  -- 关联照片，级联删除
    box_coords JSONB,                            -- 识别框JSON字符串（你传入，前端解析）
    
    -- 状态追踪
    status VARCHAR(20) DEFAULT 'pending',        -- pending/success/failed
    error_msg TEXT,                              -- 失败原因
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    UNIQUE(photo_id)                             -- 一张照片对应一个识别结果
);

-- 索引
CREATE INDEX idx_yb_detections_photo ON yuanba_photo_detections(photo_id);
CREATE INDEX idx_yb_detections_status ON yuanba_photo_detections(status);


-- ============================================
-- 触发器：自动更新 updated_at
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_yb_photos_updated_at
    BEFORE UPDATE ON yuanba_photos
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_yb_detections_updated_at
    BEFORE UPDATE ON yuanba_photo_detections
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();


-- ============================================
-- 注释说明
-- ============================================
COMMENT ON TABLE yuanba_photos IS '源霸设备照片主表（下载到本地服务器）';
COMMENT ON TABLE yuanba_photo_detections IS '照片识别结果表（存储YOLO检测框JSON）';
COMMENT ON COLUMN yuanba_photo_detections.box_coords IS '识别框数据JSON字符串，格式由前端定义和解析';