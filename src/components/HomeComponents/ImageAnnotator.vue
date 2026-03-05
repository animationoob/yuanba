<template>
  <div class="image-annotator" ref="containerRef">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-button-group>
          <el-button 
            :type="mode === 'draw' ? 'primary' : 'default'" 
            size="small"
            @click="mode = 'draw'"
          >
            <el-icon><Edit /></el-icon> 画框
          </el-button>
          <el-button 
            :type="mode === 'select' ? 'primary' : 'default'" 
            size="small"
            @click="mode = 'select'"
          >
            <el-icon><Pointer /></el-icon> 选择
          </el-button>
          <el-button 
            type="danger" 
            size="small"
            @click="deleteSelected"
            :disabled="selectedIndex === null"
          >
            <el-icon><Delete /></el-icon> 删除
          </el-button>
        </el-button-group>
        
        <!-- 标签编辑区域 -->
        <div class="label-editor" v-if="mode === 'draw' || selectedIndex !== null">
          <span class="label-text">标签:</span>
          <el-select 
            v-if="selectedIndex !== null"
            v-model="boxes[selectedIndex].label" 
            size="small" 
            style="width: 120px"
            @change="emitUpdate"
            placeholder="选择标签"
            filterable
            allow-create
          >
            <el-option 
              v-for="tag in predefinedTags" 
              :key="tag" 
              :label="tag" 
              :value="tag" 
            />
          </el-select>
          <el-select 
            v-else
            v-model="currentLabel" 
            size="small" 
            style="width: 120px"
            placeholder="选择标签"
            filterable
            allow-create
          >
            <el-option 
              v-for="tag in predefinedTags" 
              :key="tag" 
              :label="tag" 
              :value="tag" 
            />
          </el-select>
        </div>
      </div>

      <el-button 
        type="primary" 
        size="small"
        @click="toggleFullscreen"
      >
        <el-icon><FullScreen /></el-icon> 全屏
      </el-button>
    </div>

    <div class="canvas-container">
      <v-stage 
        ref="stageRef"
        :config="stageConfig"
        @click="handleStageClick"
        @mousemove="handleMouseMove"
      >
        <v-layer>
          <v-image 
            :config="imageConfig"
            @load="onImageLoad"
          />
          
          <v-group 
            v-for="(box, index) in konvaBoxes" 
            :key="box.id"
            :config="{ 
              draggable: mode === 'select',
              x: 0, 
              y: 0
            }"
            @dragend="(e: any) => onBoxDragEnd(e, index)"
            @transformend="(e: any) => onBoxTransformEnd(e, index)"
            @click="(e: any) => selectBox(e, index)"
          >
            <v-rect 
              :config="getRectConfig(box)"
            />
            <v-text 
              :config="getLabelConfig(box, index)"
            />
            
            <v-rect 
              v-if="mode === 'select' && selectedIndex === index"
              :config="getHandleConfig(box)"
              @dragmove="(e: any) => onHandleDrag(e, index)"
            />
          </v-group>
          
          <v-rect 
            v-if="mode === 'draw' && drawingBox"
            :config="getDrawingBoxConfig()"
          />
        </v-layer>
      </v-stage>

      <div v-if="!imageLoaded" class="loading-overlay">
        <el-icon class="loading-icon"><Loading /></el-icon>
        <span>加载图片中...</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick, watch } from 'vue';
import screenfull from 'screenfull';
import { Stage as VStage, Layer as VLayer, Image as VImage, Rect as VRect, Text as VText, Group as VGroup } from 'vue-konva';
import { Edit, Pointer, Delete, FullScreen, Loading } from '@element-plus/icons-vue';


interface Box {
  id: string;
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  label: string;
}

const BASE_API_URL = 'http://221.226.189.70:9320'

const props = defineProps<{
  imageSrc: string;
  initialBoxes: string;
}>();

const emit = defineEmits<{
  (e: 'update:boxes', value: string): void;
}>();

const containerRef = ref<HTMLElement>();
const stageRef = ref<any>(null);
const imageElement = ref<HTMLImageElement>();

const mode = ref<'draw' | 'select'>('select');
const isFullscreen = ref(false);
const selectedIndex = ref<number | null>(null);
const imageLoaded = ref(false);

// 预定义标签列表
const predefinedTags = ref(['moth', 'larva', 'butterfly', ' beetle', 'other']);
const currentLabel = ref('moth'); // 默认标签

const imageConfig = ref({
  image: null as any,
  x: 0,
  y: 0,
  width: 0,
  height: 0,
});

const stageSize = ref({ width: 0, height: 0 });
const boxes = ref<Box[]>([]);
const drawingStart = ref<{ x: number; y: number } | null>(null);
const drawingBox = ref<{ x: number; y: number; width: number; height: number } | null>(null);

// 加载图片
const loadImage = () => {

  // 先打印看看父组件传进来的是什么
  console.log('【调试】props.imageSrc:', props.imageSrc)
  
  let imageUrl = props.imageSrc
  
  if (!imageUrl.startsWith('http')) {
    // 检查是否已经是完整路径
    if (imageUrl.startsWith('/data/images')) {
      imageUrl = `${BASE_API_URL}/yuanbaApi${imageUrl}`
    } else if (imageUrl.startsWith('/')) {
      imageUrl = `${BASE_API_URL}/yuanbaApi/data/images${imageUrl}`
    } else {
      imageUrl = `${BASE_API_URL}/yuanbaApi/data/images/${imageUrl}`
    }
  }
  
  // 关键：打印最终生成的 URL
  console.log('【调试】最终请求 URL:', imageUrl)
  const img = new Image();
  img.src = props.imageSrc;
  
  img.onload = () => {
    imageElement.value = img;
    imageConfig.value.image = img;
    imageConfig.value.width = img.width;
    imageConfig.value.height = img.height;
    imageLoaded.value = true;
    updateStageSize();
  };
  
  img.onerror = (err) => {
    console.error('图片加载失败:', err);
    imageLoaded.value = false;
  };
};

// 更新舞台尺寸
const updateStageSize = () => {
  if (!containerRef.value || !imageElement.value) return;
  
  const rect = containerRef.value.getBoundingClientRect();
  const maxWidth = rect.width;
  const maxHeight = window.innerHeight * 0.7;
  
  const img = imageElement.value;
  const ratio = Math.min(maxWidth / img.width, maxHeight / img.height, 1);
  
  stageSize.value = {
    width: img.width * ratio,
    height: img.height * ratio,
  };
  
  imageConfig.value.x = 0;
  imageConfig.value.y = 0;
  imageConfig.value.width = img.width * ratio;
  imageConfig.value.height = img.height * ratio;
};

const stageConfig = computed(() => ({
  width: stageSize.value.width || 800,
  height: stageSize.value.height || 600,
}));

// 解析初始框数据
const parseInitialBoxes = () => {
  if (!props.initialBoxes || props.initialBoxes === '[]') return [];
  
  try {
    const parsed = JSON.parse(props.initialBoxes);
    if (Array.isArray(parsed)) {
      return parsed.map((item: any[], index: number) => ({
        id: `box_${index}_${Date.now()}`,
        x1: parseFloat(item[0]),
        y1: parseFloat(item[1]),
        x2: parseFloat(item[2]),
        y2: parseFloat(item[3]),
        label: item[4] || 'moth',
      })).filter(box => !isNaN(box.x1) && !isNaN(box.y1) && !isNaN(box.x2) && !isNaN(box.y2));
    }
  } catch (e) {
    console.error('解析框数据失败:', e);
    console.error('原始数据:', props.initialBoxes);
  }
  
  return [];
};

const konvaBoxes = computed(() => boxes.value);

const getRectConfig = (box: Box) => {
  const width = stageSize.value.width || 1;
  const height = stageSize.value.height || 1;
  
  return {
    x: box.x1 * width,
    y: box.y1 * height,
    width: (box.x2 - box.x1) * width,
    height: (box.y2 - box.y1) * height,
    stroke: selectedIndex.value === boxes.value.indexOf(box) ? '#67c23a' : '#ff0000',
    strokeWidth: selectedIndex.value === boxes.value.indexOf(box) ? 3 : 2,
    fill: 'rgba(255, 0, 0, 0.1)',
    listening: true,
  };
};

const getLabelConfig = (box: Box, index: number) => {
  const width = stageSize.value.width || 1;
  const height = stageSize.value.height || 1;
  
  return {
    x: box.x1 * width + 5,
    y: box.y1 * height + 20,
    text: `[${index + 1}] ${box.label}`,
    fontSize: 14,
    fontFamily: 'Arial, "Microsoft YaHei"',
    fill: 'white',
    backgroundColor: selectedIndex.value === index ? '#67c23a' : 'rgba(255, 0, 0, 0.8)',
    padding: 4,
    cornerRadius: 3,
  };
};

const getHandleConfig = (box: Box) => {
  const width = stageSize.value.width || 1;
  const height = stageSize.value.height || 1;
  
  const boxWidth = (box.x2 - box.x1) * width;
  const boxHeight = (box.y2 - box.y1) * height;
  const boxX = box.x1 * width;
  const boxY = box.y1 * height;
  
  return {
    x: boxX + boxWidth - 10,
    y: boxY + boxHeight - 10,
    width: 10,
    height: 10,
    fill: '#67c23a',
    draggable: true,
  };
};

const handleStageClick = (e: any) => {
  if (mode.value !== 'draw') return;
  
  const stage = stageRef.value?.getNode();
  if (!stage) return;
  
  const pointer = stage.getPointerPosition();
  if (!pointer) return;
  
  const scaleX = stage.width() / (imageElement.value?.width || 1);
  const scaleY = stage.height() / (imageElement.value?.height || 1);
  
  const x = pointer.x / scaleX;
  const y = pointer.y / scaleY;
  
  if (!drawingStart.value) {
    drawingStart.value = { x, y };
  } else {
    const x1 = Math.min(drawingStart.value.x, x) / (imageElement.value?.width || 1);
    const y1 = Math.min(drawingStart.value.y, y) / (imageElement.value?.height || 1);
    const x2 = Math.max(drawingStart.value.x, x) / (imageElement.value?.width || 1);
    const y2 = Math.max(drawingStart.value.y, y) / (imageElement.value?.height || 1);
    
    boxes.value.push({
      id: `box_${Date.now()}`,
      x1,
      y1,
      x2,
      y2,
      label: currentLabel.value, // 使用当前选择的标签
    });
    
    drawingStart.value = null;
    drawingBox.value = null;
    mode.value = 'select';
    emitUpdate();
  }
};

const handleMouseMove = (e: any) => {
  if (!drawingStart.value || mode.value !== 'draw') return;
  
  const stage = stageRef.value?.getNode();
  if (!stage) return;
  
  const pointer = stage.getPointerPosition();
  if (!pointer) return;
  
  const scaleX = stage.width() / (imageElement.value?.width || 1);
  const scaleY = stage.height() / (imageElement.value?.height || 1);
  
  const currentX = pointer.x / scaleX;
  const currentY = pointer.y / scaleY;
  
  drawingBox.value = {
    x: Math.min(drawingStart.value.x, currentX),
    y: Math.min(drawingStart.value.y, currentY),
    width: Math.abs(currentX - drawingStart.value.x),
    height: Math.abs(currentY - drawingStart.value.y),
  };
};

const getDrawingBoxConfig = () => {
  if (!drawingBox.value) return {};
  
  const scaleX = stageSize.value.width / (imageElement.value?.width || 1);
  const scaleY = stageSize.value.height / (imageElement.value?.height || 1);
  
  return {
    x: drawingBox.value.x * scaleX,
    y: drawingBox.value.y * scaleY,
    width: drawingBox.value.width * scaleX,
    height: drawingBox.value.height * scaleY,
    stroke: '#67c23a',
    strokeWidth: 2,
    fill: 'rgba(103, 194, 58, 0.1)',
  };
};

const selectBox = (e: any, index: number) => {
  if (mode.value !== 'select') return;
  selectedIndex.value = index;
  e.cancelBubble = true;
};

const onBoxDragEnd = (e: any, index: number) => {
  const node = e.target;
  const pos = node.position();
  
  const width = stageSize.value.width || 1;
  const height = stageSize.value.height || 1;
  
  const box = boxes.value[index];
  const boxWidth = (box.x2 - box.x1) * width;
  const boxHeight = (box.y2 - box.y1) * height;
  
  box.x1 = pos.x / width;
  box.y1 = pos.y / height;
  box.x2 = (pos.x + boxWidth) / width;
  box.y2 = (pos.y + boxHeight) / height;
  
  emitUpdate();
};

const onBoxTransformEnd = (e: any, index: number) => {
  const node = e.target;
  const box = boxes.value[index];
  
  const width = stageSize.value.width || 1;
  const height = stageSize.value.height || 1;
  
  box.x1 = node.x() / width;
  box.y1 = node.y() / height;
  box.x2 = (node.x() + node.width() * node.scaleX()) / width;
  box.y2 = (node.y() + node.height() * node.scaleY()) / height;
  
  emitUpdate();
};

const onHandleDrag = (e: any, index: number) => {
  const node = e.target;
  const pos = node.position();
  
  const width = stageSize.value.width || 1;
  const height = stageSize.value.height || 1;
  
  const box = boxes.value[index];
  
  box.x2 = (pos.x + 10) / width;
  box.y2 = (pos.y + 10) / height;
  
  emitUpdate();
};

const deleteSelected = () => {
  if (selectedIndex.value === null) return;
  
  boxes.value.splice(selectedIndex.value, 1);
  selectedIndex.value = null;
  emitUpdate();
};

const toggleFullscreen = () => {
  if (!containerRef.value) return;
  
  if (screenfull.isEnabled) {
    screenfull.toggle(containerRef.value);
    screenfull.on('change', () => {
      isFullscreen.value = screenfull.isFullscreen;
      nextTick(() => updateStageSize());
    });
  }
};

const onImageLoad = () => {
  // 图片加载完成
};

const emitUpdate = () => {
  const coords = boxes.value.map(box => [
    parseFloat(box.x1.toFixed(4)),
    parseFloat(box.y1.toFixed(4)),
    parseFloat(box.x2.toFixed(4)),
    parseFloat(box.y2.toFixed(4)),
    box.label
  ]);
  emit('update:boxes', JSON.stringify(coords));
};

const onResize = () => {
  updateStageSize();
};

watch(() => props.imageSrc, () => {
  loadImage();
  boxes.value = parseInitialBoxes();
});

watch(() => props.initialBoxes, () => {
  boxes.value = parseInitialBoxes();
});

onMounted(() => {
  loadImage();
  boxes.value = parseInitialBoxes();
  window.addEventListener('resize', onResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', onResize);
});
</script>

<style scoped lang="scss">
.image-annotator {
  display: flex;
  flex-direction: column;
  height: 100%;
  width: 100%;
  position: relative;

  .toolbar {
    padding: 12px;
    background: #f5f7fa;
    border-bottom: 1px solid #e4e7ed;
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: relative;
    z-index: 10;

    .toolbar-left {
      display: flex;
      align-items: center;
      gap: 16px;
    }

    .label-editor {
      display: flex;
      align-items: center;
      gap: 8px;
      padding-left: 16px;
      border-left: 1px solid #dcdfe6;

      .label-text {
        font-size: 14px;
        color: #606266;
        font-weight: 500;
      }
    }
  }

  .canvas-container {
    flex: 1;
    position: relative;
    min-height: 400px;
    background: #000;
    overflow: hidden;

    :deep(.konvajs-content) {
      position: absolute !important;
      top: 0 !important;
      left: 0 !important;
    }
  }

  .loading-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.7);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    color: #fff;
    z-index: 5;

    .loading-icon {
      font-size: 32px;
      margin-bottom: 8px;
      animation: spin 1s linear infinite;
    }
  }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

:fullscreen {
  background: #000;
  
  .image-annotator {
    height: 100vh;
    width: 100vw;
  }
  
  .toolbar {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    z-index: 1000;
    background: rgba(0, 0, 0, 0.8);
    border-bottom: 1px solid #444;
    
    :deep(.el-button) {
      color: #fff;
      border-color: #444;
    }
  }
  
  .canvas-container {
    padding-top: 60px;
  }
}
</style>