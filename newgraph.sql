-- ========== 1. 设备表（最先创建，无依赖） ==========
CREATE TABLE IF NOT EXISTS devices (
    id SERIAL PRIMARY KEY,
    device_code VARCHAR(255) UNIQUE NOT NULL,
    device_name VARCHAR(255),
    position VARCHAR(255),
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    coordi JSONB DEFAULT '{}',
    status VARCHAR(20) DEFAULT 'off',
    battery_volume INT DEFAULT 100,
    source_server VARCHAR(255) DEFAULT '114.220.74.52:8899',
    first_seen TIMESTAMP DEFAULT NOW(),
    last_online TIMESTAMP,
    is_sync_enabled BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_devices_code ON devices(device_code);
CREATE INDEX IF NOT EXISTS idx_devices_status ON devices(status);

COMMENT ON TABLE devices IS '源霸设备信息表';
COMMENT ON COLUMN devices.coordi IS '地图节点坐标，JSON格式存储';


-- ========== 2. 照片元数据表（依赖devices） ==========
CREATE TABLE IF NOT EXISTS photos (
    id SERIAL PRIMARY KEY,
    device_code VARCHAR(255) NOT NULL REFERENCES devices(device_code) ON DELETE CASCADE,
    photo_name VARCHAR(255) NOT NULL,
    photo_date DATE,
    photo_url VARCHAR(2048) NOT NULL,
    file_type VARCHAR(20) DEFAULT 'thumbnail',
    crt_time TIMESTAMP,
    relative_path VARCHAR(1024),
    source_server VARCHAR(255) DEFAULT '114.220.74.52:18183',
    is_detected BOOLEAN DEFAULT false,
    detection_id INT,  -- 先创建字段，后面加外键（避免循环依赖）
    created_at TIMESTAMP DEFAULT NOW(),
    
    UNIQUE(device_code, photo_name, photo_date)
);

-- photos索引
CREATE INDEX IF NOT EXISTS idx_photos_device_date ON photos(device_code, photo_date DESC);
CREATE INDEX IF NOT EXISTS idx_photos_detected ON photos(is_detected) WHERE is_detected = false;
CREATE INDEX IF NOT EXISTS idx_photos_detection ON photos(detection_id);

COMMENT ON TABLE photos IS '照片元数据表（只存URL，不存文件）';
COMMENT ON COLUMN photos.is_detected IS '是否已完成AI识别';


-- ========== 3. 识别结果表（最后创建，依赖photos） ==========
CREATE TABLE IF NOT EXISTS detections (
    id SERIAL PRIMARY KEY,
    photo_id INT NOT NULL REFERENCES photos(id) ON DELETE CASCADE,
    device_code VARCHAR(255) NOT NULL,
    model_version VARCHAR(100) DEFAULT 'yolov8n',
    confidence_threshold DECIMAL(3,2) DEFAULT 0.25,
    iou_threshold DECIMAL(3,2) DEFAULT 0.7,
    total_count INT DEFAULT 0,
    class_counts JSONB DEFAULT '{}',
    boxes JSONB DEFAULT '[]',
    box_coords_str TEXT,
    status VARCHAR(50) DEFAULT 'completed',
    error_msg TEXT,
    processed_by VARCHAR(50) DEFAULT 'backend',
    detection_time TIMESTAMP DEFAULT NOW(),
    created_at TIMESTAMP DEFAULT NOW()
);

-- detections索引
CREATE INDEX IF NOT EXISTS idx_detections_device ON detections(device_code, detection_time DESC);
CREATE INDEX IF NOT EXISTS idx_detections_photo ON detections(photo_id);
CREATE INDEX IF NOT EXISTS idx_detections_class_counts ON detections USING GIN(class_counts);

COMMENT ON TABLE detections IS 'YOLO识别结果表';
COMMENT ON COLUMN detections.boxes IS '检测框列表，存归一化坐标';
COMMENT ON COLUMN detections.class_counts IS '各类别数量统计，如{"moth": 5}';


-- ========== 4. 补全外键约束（解决循环依赖） ==========
-- 先检查是否存在，不存在才添加（避免重复执行报错）
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.key_column_usage 
        WHERE constraint_name = 'fk_photos_detection' 
        AND table_name = 'photos'
    ) THEN
        ALTER TABLE photos 
        ADD CONSTRAINT fk_photos_detection 
        FOREIGN KEY (detection_id) REFERENCES detections(id) ON DELETE SET NULL;
    END IF;
END $$;


-- ========== 5. 用户表（可选，沿用你之前的结构） ==========
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    token VARCHAR(255) UNIQUE NOT NULL,
    role VARCHAR(50) DEFAULT 'user',
    max_detections_per_day INT DEFAULT 1000,
    total_detected_images INT DEFAULT 0,
    last_detection_time TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

COMMENT ON TABLE users IS 'API用户表';