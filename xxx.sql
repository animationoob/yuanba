-- 1. 白蛾天表（t_moth_day）：存储每天的基础信息（率先创建）
CREATE TABLE t_moth_day (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,         -- UUID主键（PostgreSQL推荐方式）
    time_hour TIMESTAMP NOT NULL DEFAULT date_trunc('hour', now()),                         -- 时间（精确到小时，格式：yyyy-MM-dd HH:00:00）
    device_no VARCHAR(32) NOT NULL                        -- 设备号
);
-- 添加字段注释
COMMENT ON TABLE t_moth_day IS '白蛾天表（按天存储设备基础信息）';
COMMENT ON COLUMN t_moth_day.id IS '白蛾天ID（主键，UUID）';
COMMENT ON COLUMN t_moth_day.time_hour IS '时间（精确到小时）';
COMMENT ON COLUMN t_moth_day.device_no IS '设备编号';

-- 2. 白蛾小时表（t_moth_hour）：存储每小时的脉冲/温湿度数据（关联白蛾天表）
CREATE TABLE t_moth_hour (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,         -- UUID主键
    count INT NOT NULL,                                   -- 每小时捕获虫子的脉冲次数
    time_minute TIMESTAMP NOT NULL DEFAULT date_trunc('minute', now()),  -- 时间（精确到分钟）
    temperature NUMERIC(5,2) NOT NULL,                    -- 小时内温度（保留2位小数）
    humidity NUMERIC(5,2) NOT NULL,                       -- 新增：小时内湿度（保留2位小数）
    moth_day_id UUID NOT NULL,                            -- 关联白蛾天表的ID（UUID）
    -- 外键约束：关联白蛾天表，防止父表数据被误删
    CONSTRAINT fk_moth_hour_moth_day FOREIGN KEY (moth_day_id) 
        REFERENCES t_moth_day(id) ON DELETE RESTRICT
);
COMMENT ON TABLE t_moth_hour IS '白蛾小时表（按小时存储脉冲/温湿度数据）';
COMMENT ON COLUMN t_moth_hour.id IS '白蛾小时ID（主键，UUID）';
COMMENT ON COLUMN t_moth_hour.count IS '每小时捕获虫子的脉冲次数';
COMMENT ON COLUMN t_moth_hour.time_minute IS '时间（精确到分钟）';
COMMENT ON COLUMN t_moth_hour.temperature IS '小时内温度';
COMMENT ON COLUMN t_moth_hour.humidity IS '小时内湿度';
COMMENT ON COLUMN t_moth_hour.moth_day_id IS '关联t_moth_day的主键ID（UUID）';

-- 3. 图片表（t_image）：存储设备每天发送的图片信息
CREATE TABLE t_image (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,         -- UUID主键
    time_minute TIMESTAMP NOT NULL DEFAULT date_trunc('minute', now()),  -- 时间（精确到分钟）
    image_path VARCHAR(255) NOT NULL                      -- 图片存储路径（可根据实际调整长度）
);
COMMENT ON TABLE t_image IS '图片表（存储设备上传的图片路径）';
COMMENT ON COLUMN t_image.id IS '图片ID（主键，UUID）';
COMMENT ON COLUMN t_image.image_path IS '图片的存储路径/访问URL';

-- 4. 图描述表（t_image_desc）：存储YOLO识别图片后的结果
CREATE TABLE t_image_desc (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,         -- UUID主键
    quantity INT NOT NULL,                                -- YOLO识别出的白蛾数量
    box_coords TEXT NOT NULL,                             -- YOLO返回的画框坐标
    image_id UUID NOT NULL UNIQUE,                        -- 关联图片表的ID（1对1关系，加UNIQUE约束，UUID）
    -- 外键约束：关联图片表
    CONSTRAINT fk_image_desc_image FOREIGN KEY (image_id) 
        REFERENCES t_image(id) ON DELETE RESTRICT
);
COMMENT ON TABLE t_image_desc IS '图描述表（存储YOLO处理图片的结果）';
COMMENT ON COLUMN t_image_desc.id IS '图描述ID（主键，UUID）';
COMMENT ON COLUMN t_image_desc.quantity IS '识别出的白蛾数量';
COMMENT ON COLUMN t_image_desc.box_coords IS 'YOLO画框坐标（二维数组，JSON格式）';
COMMENT ON COLUMN t_image_desc.image_id IS '关联t_image的主键ID（1对1，UUID）';

-- 5. 天描述表（t_day_desc）：汇总每天的温湿度/图片/白蛾数据
CREATE TABLE t_day_desc (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,         -- UUID主键
    max_temp NUMERIC(5,2) NOT NULL,                       -- 当天最高温度
    min_temp NUMERIC(5,2) NOT NULL,                       -- 当天最低温度
    avg_temp NUMERIC(5,2) NOT NULL,                       -- 当天平均温度
    max_humidity NUMERIC(5,2) NOT NULL,                   -- 新增：当天最高湿度
    min_humidity NUMERIC(5,2) NOT NULL,                   -- 新增：当天最低湿度
    avg_humidity NUMERIC(5,2) NOT NULL,                   -- 新增：当天平均湿度
    image_id UUID NOT NULL UNIQUE,                        -- 关联图片表的ID（1对1，UUID）
    moth_day_id UUID NOT NULL UNIQUE,                     -- 关联白蛾天表的ID（1对1，UUID）
    -- 外键约束：关联图片表
    CONSTRAINT fk_day_desc_image FOREIGN KEY (image_id) 
        REFERENCES t_image(id) ON DELETE RESTRICT,
    -- 外键约束：关联白蛾天表
    CONSTRAINT fk_day_desc_moth_day FOREIGN KEY (moth_day_id) 
        REFERENCES t_moth_day(id) ON DELETE RESTRICT
);
COMMENT ON TABLE t_day_desc IS '天描述表（汇总每天的所有核心数据）';
COMMENT ON COLUMN t_day_desc.id IS '天描述ID（主键，UUID）';
COMMENT ON COLUMN t_day_desc.max_temp IS '当天最高温度';
COMMENT ON COLUMN t_day_desc.min_temp IS '当天最低温度';
COMMENT ON COLUMN t_day_desc.avg_temp IS '当天平均温度';
COMMENT ON COLUMN t_day_desc.max_humidity IS '当天最高湿度';
COMMENT ON COLUMN t_day_desc.min_humidity IS '当天最低湿度';
COMMENT ON COLUMN t_day_desc.avg_humidity IS '当天平均湿度';
COMMENT ON COLUMN t_day_desc.image_id IS '关联t_image的主键ID（1对1，UUID）';
COMMENT ON COLUMN t_day_desc.moth_day_id IS '关联t_moth_day的主键ID（1对1，UUID）';


-- +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
-- +++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++++
-- 1. 天牛设备表
CREATE TABLE tn_device (
    id      UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    code    VARCHAR(64) NOT NULL,
    name    VARCHAR(128) NOT NULL
);
COMMENT ON TABLE tn_device IS '飞蛾设备表';
COMMENT ON COLUMN tn_device.id   IS '设备主键(UUID)';
COMMENT ON COLUMN tn_device.code IS '设备编号';
COMMENT ON COLUMN tn_device.name IS '设备名称';

-- 2. 飞蛾设备表
CREATE TABLE fe_device (
    id      UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    code    VARCHAR(64) NOT NULL,
    name    VARCHAR(128) NOT NULL
);
COMMENT ON TABLE fe_device IS '天牛设备表';
COMMENT ON COLUMN fe_device.id   IS '设备主键(UUID)';
COMMENT ON COLUMN fe_device.code IS '设备编号';
COMMENT ON COLUMN fe_device.name IS '设备名称';

-- 3. 天气设备表
CREATE TABLE wt_device (
    id      UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    code    VARCHAR(64) NOT NULL,
    name    VARCHAR(128) NOT NULL,
    from_id UUID NOT NULL
);
COMMENT ON TABLE wt_device IS '天气设备表';
COMMENT ON COLUMN wt_device.id   IS '设备主键(UUID)';
COMMENT ON COLUMN wt_device.code IS '设备编号';
COMMENT ON COLUMN wt_device.name IS '设备名称';
COMMENT ON COLUMN wt_device.from_id IS '对应设备数据库id';

-- 3. 地图节点表
CREATE TABLE map_node (
    id     SERIAL PRIMARY KEY,
    name   VARCHAR(128) NOT NULL,
    coordi TEXT         NOT NULL,
    level  INTEGER      NOT NULL,
    path   TEXT         NOT NULL
);
COMMENT ON TABLE map_node IS '地图节点层级表';
COMMENT ON COLUMN map_node.id    IS '节点ID(自增)';
COMMENT ON COLUMN map_node.name  IS '节点名称';
COMMENT ON COLUMN map_node.coordi IS '节点坐标';
COMMENT ON COLUMN map_node.level IS '节点层级';
COMMENT ON COLUMN map_node.path  IS '节点路径';

-- 4. 叶子节点表（挂设备）
CREATE TABLE leaf_node (
    id             UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    path           TEXT NOT NULL,
    coordi         TEXT NOT NULL,
    device_id      UUID NOT NULL,
    from_device_table TEXT NOT NULL
);
COMMENT ON TABLE leaf_node IS '叶子节点（挂接设备）';
COMMENT ON COLUMN leaf_node.id              IS '叶子节点主键(UUID)';
COMMENT ON COLUMN leaf_node.path            IS '节点路径';
COMMENT ON COLUMN leaf_node.coordi          IS '节点坐标';
COMMENT ON COLUMN leaf_node.device_id       IS '关联设备ID';
COMMENT ON COLUMN leaf_node.from_device_table IS '设备来源表名';

-- 5. 用户表
CREATE TABLE userxx (
    id        UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name      VARCHAR(64)  NOT NULL UNIQUE,
    password  TEXT         NOT NULL,
    authority TEXT         NOT NULL
);

COMMENT ON TABLE userxx IS '用户表';
COMMENT ON COLUMN userxx.id        IS '用户主键(UUID)';
COMMENT ON COLUMN userxx.name      IS '登录名';
COMMENT ON COLUMN userxx.password  IS '密码(密文)';
COMMENT ON COLUMN userxx.authority IS '权限角色';

-- 【表1】气象设备表（配置 + 在线状态）
CREATE TABLE t_weather_device (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(10) UNIQUE NOT NULL,           -- 业务ID：0001、7777等
    query_interval INT DEFAULT 60,                   -- 查询间隔（秒）
    is_blacklisted BOOLEAN DEFAULT FALSE,            -- 黑名单标记
    is_online BOOLEAN DEFAULT FALSE,                 -- 是否在线
    last_seen TIMESTAMP,                             -- 最后收到数据时间
    client_ip INET,                                  -- DTU的IP
    client_port INT,                                 -- DTU的端口
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    CONSTRAINT chk_device_id CHECK (device_id ~ '^[0-9A-Fa-f]{4}$')
);

-- 创建更新时间触发器（自动更新 updated_at 和 is_online）
CREATE OR REPLACE FUNCTION update_weather_device_status()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    -- 5分钟内有过数据视为在线
    IF NEW.last_seen > NOW() - INTERVAL '5 minutes' THEN
        NEW.is_online := TRUE;
    ELSE
        NEW.is_online := FALSE;
    END IF;
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER trigger_weather_device_update
    BEFORE UPDATE ON t_weather_device
    FOR EACH ROW
    EXECUTE FUNCTION update_weather_device_status();

-- 【表2】气象数据表（只存有效业务数据）
CREATE TABLE t_weather_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    device_id VARCHAR(10) NOT NULL,                  -- 关联设备业务ID
    raw_data BYTEA,                                  -- 原始Modbus帧（调试用）
    
    -- 解析后的气象数据（根据你的Modbus指令）
    wind_direction FLOAT,           
    wind_speed FLOAT,               
    temperature FLOAT,              
    humidity FLOAT,                 
    pressure FLOAT,                 
    light_intensity FLOAT,          
    rainfall FLOAT,                 
    pm25 FLOAT,                     
    pm10 FLOAT,                     
    o2_concentration FLOAT,         
    co2_concentration FLOAT,        
    
    data_type VARCHAR(20),                           -- 数据类型标记（如"temp_hum"）
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 索引优化
CREATE INDEX idx_weather_data_device_id ON t_weather_data(device_id);
CREATE INDEX idx_weather_data_created_at ON t_weather_data(created_at DESC);
CREATE INDEX idx_weather_device_online ON t_weather_device(is_online) WHERE is_online = TRUE;

-- 预置黑名单 7777
INSERT INTO t_weather_device (device_id, is_blacklisted, query_interval) 
VALUES ('7777', TRUE, 0) 
ON CONFLICT (device_id) DO NOTHING;

-- 初始化：根节点“中国”
INSERT INTO map_node (name,coordi, level, path) VALUES ('中国', '[116.41,39.90]', 0, '1/');
-- 初始化：超级管理员x
INSERT INTO userxx (name, password, authority) VALUES ('超级管理员x', '$2b$12$c8TVCntsAVYIBBUn3S7wguJ8g5oPNIyvq5RIF3msQDAW4j.ta3xV6', '1')


-- ============================================
-- 方案B：数据库自动解析 JSON 框数据到统计表
-- 适用于：源霸设备(yuanba_photo_detections) + 飞蛾设备(t_image_desc)
-- ============================================

-- ============================================
-- 1. 源霸设备：yuanba_photo_detections -> yuanba_label_stats
-- ============================================

-- 创建标签统计表（只存标签和数量，不存坐标）
CREATE TABLE IF NOT EXISTS yuanba_label_stats (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    photo_id UUID NOT NULL REFERENCES yuanba_photos(id) ON DELETE CASCADE,
    class_name VARCHAR(50) NOT NULL,           -- 标签名：moth, larva等
    count INT NOT NULL DEFAULT 0,              -- 该标签数量
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(photo_id, class_name)               -- 一张照片+一个标签唯一
);

CREATE INDEX IF NOT EXISTS idx_yb_label_stats_photo ON yuanba_label_stats(photo_id);
CREATE INDEX IF NOT EXISTS idx_yb_label_stats_class ON yuanba_label_stats(class_name);
CREATE INDEX IF NOT EXISTS idx_yb_label_stats_created ON yuanba_label_stats(created_at);

COMMENT ON TABLE yuanba_label_stats IS '源霸照片标签统计表（自动解析JSON框数据）';

-- 创建触发器函数：自动解析 box_coords JSON
CREATE OR REPLACE FUNCTION parse_yb_box_to_stats()
RETURNS TRIGGER AS $$
BEGIN
    -- 先删除该照片旧的统计（支持更新操作）
    DELETE FROM yuanba_label_stats WHERE photo_id = NEW.photo_id;
    
    -- 只有识别成功且框数据不为空时才解析
    IF NEW.status = 'success' 
       AND NEW.box_coords IS NOT NULL 
       AND jsonb_array_length(NEW.box_coords::jsonb) > 0 THEN
        
        INSERT INTO yuanba_label_stats (photo_id, class_name, count)
        SELECT 
            NEW.photo_id,
            elem->>4 as class_name,              -- 提取第5个元素（索引4）作为标签名
            COUNT(*) as count
        FROM jsonb_array_elements(NEW.box_coords::jsonb) as elem
        WHERE jsonb_array_length(elem) >= 5       -- 确保数组长度足够（x1,y1,x2,y2,class）
        GROUP BY elem->>4;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- 绑定触发器（先删后建，避免重复）
DROP TRIGGER IF EXISTS trigger_parse_yb_box_stats ON yuanba_photo_detections;
CREATE TRIGGER trigger_parse_yb_box_stats
    AFTER INSERT OR UPDATE ON yuanba_photo_detections
    FOR EACH ROW
    EXECUTE FUNCTION parse_yb_box_to_stats();


-- ============================================
-- 2. 飞蛾设备：t_image_desc -> t_image_label_stats  
-- ============================================

CREATE TABLE IF NOT EXISTS t_image_label_stats (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    image_id UUID NOT NULL REFERENCES t_image(id) ON DELETE CASCADE,
    class_name VARCHAR(50) NOT NULL,
    count INT NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(image_id, class_name)
);

CREATE INDEX IF NOT EXISTS idx_tn_label_stats_image ON t_image_label_stats(image_id);
CREATE INDEX IF NOT EXISTS idx_tn_label_stats_class ON t_image_label_stats(class_name);

COMMENT ON TABLE t_image_label_stats IS '飞蛾图片标签统计表（自动解析JSON框数据）';

CREATE OR REPLACE FUNCTION parse_tn_box_to_stats()
RETURNS TRIGGER AS $$
BEGIN
    DELETE FROM t_image_label_stats WHERE image_id = NEW.image_id;
    
    IF NEW.box_coords IS NOT NULL AND jsonb_array_length(NEW.box_coords::jsonb) > 0 THEN
        INSERT INTO t_image_label_stats (image_id, class_name, count)
        SELECT 
            NEW.image_id,
            elem->>4 as class_name,
            COUNT(*) as count
        FROM jsonb_array_elements(NEW.box_coords::jsonb) as elem
        WHERE jsonb_array_length(elem) >= 5
        GROUP BY elem->>4;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_parse_tn_box_stats ON t_image_desc;
CREATE TRIGGER trigger_parse_tn_box_stats
    AFTER INSERT OR UPDATE ON t_image_desc
    FOR EACH ROW
    EXECUTE FUNCTION parse_tn_box_to_stats();


-- ============================================
-- 3. 历史数据迁移（执行一次即可）
-- ============================================

-- 迁移源霸历史数据
INSERT INTO yuanba_label_stats (photo_id, class_name, count)
SELECT 
    ypd.photo_id,
    elem->>4 as class_name,
    COUNT(*) as count
FROM yuanba_photo_detections ypd,
LATERAL jsonb_array_elements(ypd.box_coords::jsonb) as elem
WHERE ypd.status = 'success' 
  AND ypd.box_coords IS NOT NULL
  AND jsonb_array_length(elem) >= 5
GROUP BY ypd.photo_id, elem->>4
ON CONFLICT (photo_id, class_name) DO UPDATE 
SET count = EXCLUDED.count, created_at = CURRENT_TIMESTAMP;

-- 迁移飞蛾历史数据  
INSERT INTO t_image_label_stats (image_id, class_name, count)
SELECT 
    tid.image_id,
    elem->>4 as class_name,
    COUNT(*) as count
FROM t_image_desc tid,
LATERAL jsonb_array_elements(tid.box_coords::jsonb) as elem
WHERE tid.box_coords IS NOT NULL
  AND jsonb_array_length(elem) >= 5
GROUP BY tid.image_id, elem->>4
ON CONFLICT (image_id, class_name) DO UPDATE 
SET count = EXCLUDED.count, created_at = CURRENT_TIMESTAMP;


-- ============================================
-- 4. 查询示例（折线图用）
-- ============================================

-- 查询某源霸设备近7天各类害虫数量趋势
SELECT 
    DATE(yp.crt_time) as date,
    yls.class_name,
    SUM(yls.count) as daily_count
FROM yuanba_label_stats yls
JOIN yuanba_photos yp ON yls.photo_id = yp.id
WHERE yp.device_code = '你的设备编号'
  AND yp.crt_time >= CURRENT_DATE - INTERVAL '7 days'
GROUP BY DATE(yp.crt_time), yls.class_name
ORDER BY date, class_name;

-- 查询某飞蛾设备某天各时段的标签分布（需关联到设备）
SELECT 
    EXTRACT(HOUR FROM i.time_minute) as hour,
    s.class_name,
    SUM(s.count) as hourly_count
FROM t_image_label_stats s
JOIN t_image i ON s.image_id = i.id
WHERE i.time_minute >= '2024-01-01' AND i.time_minute < '2024-01-02'
GROUP BY EXTRACT(HOUR FROM i.time_minute), s.class_name
ORDER BY hour;