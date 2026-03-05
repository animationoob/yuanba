<template>
  <div class="image-data-table">
    <!-- 工具栏 -->
    <div class="table-toolbar">
      <div class="left">
        <span class="info">设备: {{ deviceCode }} | 共 {{ total }} 条记录</span>
      </div>
      <div class="right">
        <el-button 
          type="success" 
          @click="downloadSelected" 
          :disabled="selectedImages.length === 0"
        >
          <el-icon><Download /></el-icon> 下载选中 ({{ selectedImages.length }})
        </el-button>
        <el-button type="primary" @click="downloadAll">
          <el-icon><FolderOpened /></el-icon> 下载全部
        </el-button>
      </div>
    </div>

    <!-- 表格 -->
    <el-table 
      :data="tableData" 
      border 
      stripe 
      v-loading="loading"
      @selection-change="handleSelectionChange"
      max-height="600"
    >
      <el-table-column type="selection" width="50" />
      <el-table-column label="检测时间" width="160" fixed="left">
        <template #default="{ row }">
          <el-tag size="small">{{ formatTime(row.time) }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="预览图" width="120">
        <template #default="{ row }">
          <el-image 
            :src="getImagePath(row.imgpath)" 
            fit="cover"
            style="width: 100px; height: 100px; border-radius: 4px"
            :preview-src-list="[getImagePath(row.imgpath)]"
            lazy
          />
        </template>
      </el-table-column>
      <el-table-column prop="quantity" label="捕捉数量" width="100" sortable>
        <template #default="{ row }">
          <el-tag type="danger" size="large" effect="dark">
            {{ row.quantity }}只
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="检测框数" width="100">
        <template #default="{ row }">
          {{ parseBoxes(row.box_coords).length }}个
        </template>
      </el-table-column>
      <el-table-column label="操作" width="120" fixed="right">
        <template #default="{ row }">
          <el-button 
            type="primary" 
            size="small"
            @click="downloadSingle(row)"
          >
            <el-icon><Download /></el-icon> 下载
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="table-pagination">
      <el-pagination
        v-model:current-page="pageNo"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next, sizes"
        :page-sizes="[8, 16, 32, 64]"
        @size-change="handleSizeChange"
        @current-change="loadImages"
        style="margin-top: 20px"
      />
    </div>

    <!-- 下载进度弹窗 -->
    <el-dialog 
      v-model="downloadDialogVisible" 
      title="下载进度"
      width="400px"
      :close-on-click-modal="false"
      :close-on-press-escape="false"
      :show-close="false"
    >
      <el-progress 
        :percentage="downloadProgress" 
        :status="downloadStatus"
        :stroke-width="20"
        text-inside
      />
      <div style="margin-top: 15px; text-align: center">
        <span>{{ downloadMessage }}</span>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { generalDeviceAPI } from '@/api/generalDevice'
import { API_BASE_URL } from '@/api/adminDevice'  // 从 adminDevice 引入配置
import { Download, FolderOpened } from '@element-plus/icons-vue'
import JSZip from 'jszip'
import FileSaver from 'file-saver'

const props = defineProps({
  deviceId: { type: String, required: true },
  deviceCode: { type: String, required: true },
  deviceType: { 
    type: String as () => 'tn' | 'fe' | 'yb' | 'wt', 
    required: true 
  }
})

const emit = defineEmits(['download-complete'])

// 表格数据
const loading = ref(false)
const tableData = ref<any[]>([])
const total = ref(0)
const pageNo = ref(1)
const pageSize = ref(8)
const selectedImages = ref<any[]>([])

// 下载状态
const downloadDialogVisible = ref(false)
const downloadProgress = ref(0)
const downloadMessage = ref('')
const downloadStatus = ref('')

// 格式化时间
const formatTime = (timeStr: string) => {
  if (!timeStr) return '--'
  const date = new Date(timeStr)
  return date.toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 解析检测框
const parseBoxes = (boxCoords: string) => {
  if (!boxCoords) return []
  try {
    const parsed = JSON.parse(boxCoords)
    if (Array.isArray(parsed)) {
      return parsed.filter(item => Array.isArray(item) && item.length >= 5).map(item => ({
        x1: parseFloat(item[0]),
        y1: parseFloat(item[1]),
        x2: parseFloat(item[2]),
        y2: parseFloat(item[3]),
        label: item[4] || '飞蛾'
      }))
    }
    return []
  } catch (e) {
    // 兼容旧格式分号分隔
    return boxCoords.split(';').map(box => {
      const parts = box.split(',')
      return {
        x1: parseFloat(parts[0]),
        y1: parseFloat(parts[1]),
        x2: parseFloat(parts[2]),
        y2: parseFloat(parts[3]),
        label: parts[4] || '飞蛾'
      }
    }).filter(b => !isNaN(b.x1))
  }
}

// 修复：使用从 adminDevice 引入的 API_BASE_URL
const getImagePath = (imgPath: string) => {
  if (!imgPath) return ''
  
  // 如果已经是完整URL，直接返回
  if (imgPath.startsWith('http')) {
    return imgPath
  }
  
  if (imgPath.startsWith('/data/images')) {
    return `${API_BASE_URL}${imgPath}`
  }

  // 如果路径以 /static 开头，直接拼接基础URL
  if (imgPath.startsWith('/static')) {
    return `${API_BASE_URL}${imgPath}`
  }
  
  // 否则拼接 /static/ 前缀，例如 /61001/xxx.jpg -> /static/61001/xxx.jpg
  return `${API_BASE_URL}/data/images${imgPath.startsWith('/') ? '' : '/'}${imgPath}`
}

// 加载表格数据
const loadImages = async () => {
  loading.value = true
  try {
    // 修复：传递正确的参数 (query对象, deviceType)
    const response = await generalDeviceAPI.getAllImages(
      {
        xx_id: props.deviceId,
        page_size: pageSize.value,
        page_no: pageNo.value
      },
      props.deviceType as 'tn' | 'fe' | 'yb' | 'wt'
    )
    
    if (response.code === 0) {
      tableData.value = response.data || []
      total.value = response.total || response.data?.length || 0
    }
  } catch (error: any) {
    console.error('加载表格数据失败:', error)
    ElMessage.error('加载失败: ' + (error.message || '未知错误'))
  } finally {
    loading.value = false
  }
}

// 处理选择变化
const handleSelectionChange = (selection: any[]) => {
  selectedImages.value = selection
}

// 处理分页大小变化
const handleSizeChange = (size: number) => {
  pageSize.value = size
  pageNo.value = 1
  loadImages()
}

// 修复后的下载单张图片 - 使用 getImagePath
const downloadSingle = async (row: any) => {
  try {
    const fullPath = getImagePath(row.imgpath)
    console.log('下载图片URL:', fullPath)
    
    const response = await fetch(fullPath)
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `检测图片_${props.deviceCode}_${new Date(row.time).getTime()}.jpg`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
    ElMessage.success('图片下载成功')
  } catch (error) {
    console.error('下载失败:', error)
    ElMessage.error('下载失败: ' + (error instanceof Error ? error.message : '未知错误'))
  }
}

// 下载选中图片
const downloadSelected = async () => {
  if (selectedImages.value.length === 0) {
    ElMessage.warning('请先选择图片')
    return
  }
  
  await downloadImages(selectedImages.value, '选中图片')
}

// 下载所有图片
const downloadAll = async () => {
  loading.value = true
  downloadMessage.value = '正在加载全部图片列表...'
  downloadDialogVisible.value = true
  
  try {
    let allImages: any[] = []
    let page = 1
    const size = 50
    
    while (true) {
      const response = await generalDeviceAPI.getAllImages({
        xx_id: props.deviceId,
        page_size: size,
        page_no: page
      },
      props.deviceType as 'tn' | 'fe' | 'yb' | 'wt'
    )
      
      if (response.code !== 0 || !response.data || response.data.length === 0) {
        break
      }
      
      allImages = allImages.concat(response.data)
      
      if (response.data.length < size) {
        break
      }
      
      page++
      downloadProgress.value = Math.min(10, (page / 10) * 10)
    }
    
    await downloadImages(allImages, '全部图片')
  } catch (error: any) {
    console.error('下载失败:', error)
    ElMessage.error('下载失败: ' + (error.message || '未知错误'))
  } finally {
    loading.value = false
    downloadDialogVisible.value = false
    downloadProgress.value = 0
  }
}

// 修复后的批量下载 - 使用 getImagePath 处理每一张图片
const downloadImages = async (images: any[], type: string) => {
  const zip = new JSZip()
  const folder = zip.folder(`飞蛾检测图片_${props.deviceCode}_${new Date().toLocaleDateString('zh-CN')}`)
  
  let completed = 0
  const total = images.length
  
  downloadMessage.value = `正在准备下载 ${total} 张图片...`
  downloadProgress.value = 0
  downloadStatus.value = ''
  downloadDialogVisible.value = true

  const concurrency = 3 // 降低并发避免被封
  const chunks = Math.ceil(total / concurrency)
  
  for (let i = 0; i < chunks; i++) {
    const start = i * concurrency
    const end = Math.min(start + concurrency, total)
    const chunk = images.slice(start, end)
    
    await Promise.all(
      chunk.map(async (img) => {
        try {
          // 关键修复：使用 getImagePath 处理路径
          const imageUrl = getImagePath(img.imgpath)
          const response = await fetch(imageUrl)
          
          if (!response.ok) {
            throw new Error(`HTTP ${response.status}`)
          }
          
          const blob = await response.blob()
          const timeStr = new Date(img.time).toLocaleString('zh-CN').replace(/[/:]/g, '-')
          const fileName = `${timeStr}_数量${img.quantity}.jpg`
          folder!.file(fileName, blob)
          
          completed++
          downloadProgress.value = Math.floor((completed / total) * 100)
          downloadMessage.value = `正在下载: ${completed}/${total}`
        } catch (error) {
          console.error(`下载失败: ${img.imageid || img.id}`, error)
          completed++
          downloadProgress.value = Math.floor((completed / total) * 100)
        }
      })
    )
  }
  
  // 生成CSV
  const csvContent = images.map(img => 
    `"${formatTime(img.time)}","${img.quantity}","${parseBoxes(img.box_coords).length}"`
  ).join('\n')
  folder!.file('图片信息.csv', '\uFEFF检测时间,捕捉数量,检测框数\n' + csvContent)
  
  downloadMessage.value = '正在打包文件...'
  downloadProgress.value = 95
  
  const content = await zip.generateAsync({ type: 'blob' }, (metadata) => {
    downloadProgress.value = 95 + Math.floor(metadata.percent / 20)
  })
  
  FileSaver.saveAs(content, `飞蛾检测图片_${props.deviceCode}_${Date.now()}.zip`)
  
  downloadProgress.value = 100
  downloadStatus.value = 'success'
  downloadMessage.value = '下载完成！'
  
  emit('download-complete', total)
  
  setTimeout(() => {
    downloadDialogVisible.value = false
    downloadProgress.value = 0
    downloadStatus.value = ''
  }, 2000)
}

// 初始化
onMounted(() => {
  loadImages()
})

watch(pageNo, () => {
  loadImages()
})

watch(pageSize, () => {
  pageNo.value = 1
  loadImages()
})
</script>

<style scoped lang="scss">
.image-data-table {
  .table-toolbar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 15px;
    padding: 10px;
    background: #f8f9fa;
    border-radius: 8px;
    
    .info {
      font-size: 14px;
      color: #4a5568;
      font-weight: 500;
    }
    
    .right {
      display: flex;
      gap: 10px;
    }
  }
  
  .table-pagination {
    margin-top: 20px;
    display: flex;
    justify-content: center;
  }
}

@media (max-width: 768px) {
  .image-data-table {
    .table-toolbar {
      flex-direction: column;
      gap: 10px;
      
      .right {
        width: 100%;
        justify-content: flex-end;
      }
    }
  }
}
</style>