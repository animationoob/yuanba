<template>
  <div class="insect-guide">
    <!-- 头部区域 -->
    <header class="header">
      <div class="header-content">
        <h1 class="title">
          <span class="icon">🦋</span>
          AI昆虫识别图鉴
          <span class="icon">🐛</span>
        </h1>
        <p class="subtitle">基于深度学习技术的智能昆虫识别系统，支持63种常见昆虫精准识别</p>
        
        <!-- 统计信息 -->
        <div class="stats">
          <div class="stat-item">
            <span class="stat-number">63</span>
            <span class="stat-label">支持识别种类</span>
          </div>
          <div class="stat-item">
            <span class="stat-number">98%</span>
            <span class="stat-label">识别准确率</span>
          </div>
          <div class="stat-item">
            <span class="stat-number">< 1s</span>
            <span class="stat-label">识别速度</span>
          </div>
        </div>
      </div>
    </header>

    <!-- 搜索和筛选区域 -->
    <div class="search-section">
      <div class="search-box">
        <span class="search-icon">🔍</span>
        <input 
          v-model="searchQuery" 
          type="text" 
          placeholder="搜索昆虫名称..." 
          class="search-input"
        />
        <button v-if="searchQuery" @click="searchQuery = ''" class="clear-btn">×</button>
      </div>
      
      <!-- 分类筛选 -->
      <div class="filter-tags">
        <button 
          v-for="category in categories" 
          :key="category.value"
          @click="activeCategory = category.value"
          :class="['filter-tag', { active: activeCategory === category.value }]"
        >
          {{ category.label }}
        </button>
      </div>
    </div>

    <!-- 昆虫网格展示 -->
    <main class="insect-grid">
      <div 
        v-for="insect in filteredInsects" 
        :key="insect.id"
        class="insect-card"
        @click="openDetail(insect)"
      >
        <div class="card-image-wrapper">
          <img 
            :src="insect.image" 
            :alt="insect.name"
            class="card-image"
            loading="lazy"
            @error="handleImageError($event, insect)"
          />
          <div class="card-overlay">
            <span class="view-btn">查看详情</span>
          </div>
        </div>
        <div class="card-info">
          <h3 class="insect-name">{{ insect.name }}</h3>
          <span class="insect-category">{{ getCategoryLabel(insect.category) }}</span>
        </div>
        <div class="card-number">#{{ String(insect.id + 1).padStart(2, '0') }}</div>
      </div>
    </main>

    <!-- 空状态 -->
    <div v-if="filteredInsects.length === 0" class="empty-state">
      <span class="empty-icon">🔍</span>
      <p>未找到匹配的昆虫</p>
      <button @click="resetFilters" class="reset-btn">重置筛选</button>
    </div>

    <!-- 详情弹窗 -->
    <transition name="modal">
      <div v-if="selectedInsect" class="modal-overlay" @click.self="closeDetail">
        <div class="modal-content">
          <button class="modal-close" @click="closeDetail">×</button>
          <div class="modal-body">
            <div class="modal-image-wrapper">
              <img 
                :src="selectedInsect.image" 
                :alt="selectedInsect.name"
                class="modal-image"
                @error="handleModalImageError"
              />
            </div>
            <div class="modal-info">
              <h2 class="modal-title">{{ selectedInsect.name }}</h2>
              <span class="modal-category">{{ getCategoryLabel(selectedInsect.category) }}</span>
              <div class="modal-divider"></div>
              <p class="modal-description">{{ selectedInsect.description || getDefaultDescription(selectedInsect.name) }}</p>
              <div class="modal-features">
                <h4>识别特征</h4>
                <ul>
                  <li>体型特征明显，易于识别</li>
                  <li>可通过AI模型快速准确识别</li>
                  <li>支持实时拍照识别功能</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </div>
    </transition>

    <!-- 页脚 -->
    <footer class="footer">
      <p>© 2024 AI昆虫识别系统 | 让昆虫识别更简单</p>
    </footer>
  </div>
</template>

<script>
export default {
  name: 'InsectGuide',
  data() {
    // 文件名映射（包含分类子目录）
    // 格式: ID: [文件夹, 文件名]
    const imageMap = {
      0: ['beetle', '00_婪步甲.jpg'],
      1: ['beetle', '01_隐翅虫.png'],
      2: ['moth', '02_斜纹天蛾.jpg'],
      3: ['moth', '03_斜纹夜蛾.png'],
      4: ['other', '04_蚂蚁.jpeg'],
      5: ['beetle', '05_拟步甲.jpg'],
      6: ['moth', '06_金星尺蛾.jpg'],
      7: ['bug', '07_缘蝽.jpg'],
      8: ['moth', '08_螟蛾.jpg'],
      9: ['moth', '09_鹿蛾.jpg'],
      10: ['bug', '10_长蝽.jpg'],
      11: ['moth', '11_灯蛾.jpg'],
      12: ['bug', '12_绿岱蝽.jpg'],
      13: ['other', '13_姬蜂.jpg'],
      14: ['moth', '14_甜菜夜蛾.jpg'],
      15: ['moth', '15_玉米螟.jpg'],
      16: ['moth', '16_白雪灯蛾.webp'],
      17: ['moth', '17_艾尺蠖.png'],
      18: ['other', '18_蠼螋.jpg'],
      19: ['moth', '19_桃蛀螟.jpg'],
      20: ['other', '20_蜜蜂.png'],
      21: ['moth', '21_红天蛾.jpg'],
      22: ['beetle', '22_金龟子.png'],
      23: ['other', '23_蟋蟀.jpg'],
      24: ['beetle', '24_松墨天牛.jpg'],
      25: ['beetle', '25_天牛.jpg'],
      26: ['bug', '26_蝽象.jpg'],
      27: ['moth', '27_蝶青尺蛾.jpg'],
      28: ['beetle', '28_磕头虫.webp'],
      29: ['moth', '29_舞毒蛾.jpeg'],
      30: ['other', '30_蝼蛄.jpg'],
      31: ['beetle', '31_蔗龟.jpg'],
      32: ['bug', '32_猎蝽.jpg'],
      33: ['moth', '33_松毛虫.jpg'],
      34: ['moth', '34_白螟.webp'],
      35: ['moth', '35_桃柱螟.jpg'],
      36: ['moth', '36_红缘灯蛾.jpg'],
      37: ['other', '37_马蜂.jpg'],
      38: ['other', '38_螽斯.png'],
      39: ['other', '39_蝉.jpg'],
      40: ['moth', '40_朋闪夜蛾.webp'],
      41: ['moth', '41_杨小舟蛾.jpg'],
      42: ['beetle', '42_步甲.jpg'],
      43: ['moth', '43_三色星灯蛾.jpg'],
      44: ['moth', '44_雪苔蛾.jpg'],
      45: ['moth', '45_马尾松毛虫.jpg'],
      46: ['moth', '46_灰翅夜蛾.jpg'],
      47: ['other', '47_大蚊.jpg'],
      48: ['moth', '48_夜蛾.webp'],
      49: ['moth', '49_豹纹蠹蛾.jpg'],
      50: ['bug', '50_长蝽.jpg'],
      51: ['beetle', '51_蜣螂.jpg'],
      52: ['moth', '52_尺蠖.jpg'],
      53: ['moth', '53_黄黑纹野螟.jpg'],
      54: ['beetle', '54_龙虱.webp'],
      55: ['moth', '55_拟三色星灯蛾.jpg'],
      56: ['beetle', '56_象甲.jpg'],
      57: ['moth', '57_乌灯蛾.jpg'],
      58: ['beetle', '58_小蕈甲.jpg'],
      59: ['moth', '59_超桥夜蛾.webp'],
      60: ['moth', '60_一点拟灯蛾.jpg'],
      61: ['moth', '61_豹纹尺蛾.jpg'],
      62: ['other', '62_知了.jpg'],
      63: ['beetle', '63_稻水象甲.jpg']
    }

    // 获取本地图片路径（含分类文件夹）
    const getImg = (id) => {
      const mapping = imageMap[id]
      if (!mapping) {
        console.warn(`未找到 ID ${id} 对应的图片映射`)
        return ''
      }
      const [folder, fileName] = mapping
      return `/insectphotos/${folder}/${fileName}`
    }

    return {
      searchQuery: '',
      activeCategory: 'all',
      selectedInsect: null,
      categories: [
        { value: 'all', label: '全部' },
        { value: 'beetle', label: '甲虫类' },
        { value: 'moth', label: '蛾类' },
        { value: 'bug', label: '蝽类' },
        { value: 'other', label: '其他' }
      ],
      insects: [
        { id: 0, name: '婪步甲', category: 'beetle', image: getImg(0) },
        { id: 1, name: '隐翅虫', category: 'beetle', image: getImg(1) },
        { id: 2, name: '斜纹天蛾', category: 'moth', image: getImg(2) },
        { id: 3, name: '斜纹夜蛾', category: 'moth', image: getImg(3) },
        { id: 4, name: '蚂蚁', category: 'other', image: getImg(4) },
        { id: 5, name: '拟步甲', category: 'beetle', image: getImg(5) },
        { id: 6, name: '金星尺蛾', category: 'moth', image: getImg(6) },
        { id: 7, name: '缘蝽', category: 'bug', image: getImg(7) },
        { id: 8, name: '螟蛾', category: 'moth', image: getImg(8) },
        { id: 9, name: '鹿蛾', category: 'moth', image: getImg(9) },
        { id: 10, name: '长蝽', category: 'bug', image: getImg(10) },
        { id: 11, name: '灯蛾', category: 'moth', image: getImg(11) },
        { id: 12, name: '绿岱蝽', category: 'bug', image: getImg(12) },
        { id: 13, name: '姬蜂', category: 'other', image: getImg(13) },
        { id: 14, name: '甜菜夜蛾', category: 'moth', image: getImg(14) },
        { id: 15, name: '玉米螟', category: 'moth', image: getImg(15) },
        { id: 16, name: '白雪灯蛾', category: 'moth', image: getImg(16) },
        { id: 17, name: '艾尺蠖', category: 'moth', image: getImg(17) },
        { id: 18, name: '蠼螋', category: 'other', image: getImg(18) },
        { id: 19, name: '桃蛀螟', category: 'moth', image: getImg(19) },
        { id: 20, name: '蜜蜂', category: 'other', image: getImg(20) },
        { id: 21, name: '红天蛾', category: 'moth', image: getImg(21) },
        { id: 22, name: '金龟子', category: 'beetle', image: getImg(22) },
        { id: 23, name: '蟋蟀', category: 'other', image: getImg(23) },
        { id: 24, name: '松墨天牛', category: 'beetle', image: getImg(24) },
        { id: 25, name: '天牛', category: 'beetle', image: getImg(25) },
        { id: 26, name: '蝽象', category: 'bug', image: getImg(26) },
        { id: 27, name: '蝶青尺蛾', category: 'moth', image: getImg(27) },
        { id: 28, name: '磕头虫', category: 'beetle', image: getImg(28) },
        { id: 29, name: '舞毒蛾', category: 'moth', image: getImg(29) },
        { id: 30, name: '蝼蛄', category: 'other', image: getImg(30) },
        { id: 31, name: '蔗龟', category: 'beetle', image: getImg(31) },
        { id: 32, name: '猎蝽', category: 'bug', image: getImg(32) },
        { id: 33, name: '松毛虫', category: 'moth', image: getImg(33) },
        { id: 34, name: '白螟', category: 'moth', image: getImg(34) },
        { id: 35, name: '桃柱螟', category: 'moth', image: getImg(35) },
        { id: 36, name: '红缘灯蛾', category: 'moth', image: getImg(36) },
        { id: 37, name: '马蜂', category: 'other', image: getImg(37) },
        { id: 38, name: '螽斯', category: 'other', image: getImg(38) },
        { id: 39, name: '蝉', category: 'other', image: getImg(39) },
        { id: 40, name: '朋闪夜蛾', category: 'moth', image: getImg(40) },
        { id: 41, name: '杨小舟蛾', category: 'moth', image: getImg(41) },
        { id: 42, name: '步甲', category: 'beetle', image: getImg(42) },
        { id: 43, name: '三色星灯蛾', category: 'moth', image: getImg(43) },
        { id: 44, name: '雪苔蛾', category: 'moth', image: getImg(44) },
        { id: 45, name: '马尾松毛虫', category: 'moth', image: getImg(45) },
        { id: 46, name: '灰翅夜蛾', category: 'moth', image: getImg(46) },
        { id: 47, name: '大蚊', category: 'other', image: getImg(47) },
        { id: 48, name: '夜蛾', category: 'moth', image: getImg(48) },
        { id: 49, name: '豹纹蠹蛾', category: 'moth', image: getImg(49) },
        { id: 50, name: '长蝽', category: 'bug', image: getImg(50) },
        { id: 51, name: '蜣螂', category: 'beetle', image: getImg(51) },
        { id: 52, name: '尺蠖', category: 'moth', image: getImg(52) },
        { id: 53, name: '黄黑纹野螟', category: 'moth', image: getImg(53) },
        { id: 54, name: '龙虱', category: 'beetle', image: getImg(54) },
        { id: 55, name: '拟三色星灯蛾', category: 'moth', image: getImg(55) },
        { id: 56, name: '象甲', category: 'beetle', image: getImg(56) },
        { id: 57, name: '乌灯蛾', category: 'moth', image: getImg(57) },
        { id: 58, name: '小蕈甲', category: 'beetle', image: getImg(58) },
        { id: 59, name: '超桥夜蛾', category: 'moth', image: getImg(59) },
        { id: 60, name: '一点拟灯蛾', category: 'moth', image: getImg(60) },
        { id: 61, name: '豹纹尺蛾', category: 'moth', image: getImg(61) },
        { id: 62, name: '知了', category: 'other', image: getImg(62) },
        { id: 63, name: '稻水象甲', category: 'beetle', image: getImg(63) }
      ]
    }
  },
  computed: {
    filteredInsects() {
      let result = this.insects
      
      if (this.searchQuery.trim()) {
        const query = this.searchQuery.toLowerCase()
        result = result.filter(insect => 
          insect.name.toLowerCase().includes(query)
        )
      }
      
      if (this.activeCategory !== 'all') {
        result = result.filter(insect => insect.category === this.activeCategory)
      }
      
      return result
    }
  },
  methods: {
    getCategoryLabel(category) {
      const map = {
        beetle: '甲虫类',
        moth: '蛾类',
        bug: '蝽类',
        other: '其他'
      }
      return map[category] || '其他'
    },
    getDefaultDescription(name) {
      return `${name}是AI昆虫识别系统支持的识别对象之一。通过深度学习技术，我们的模型能够准确识别这种昆虫，帮助用户快速了解周围昆虫的种类。`
    },
    openDetail(insect) {
      this.selectedInsect = insect
      document.body.style.overflow = 'hidden'
    },
    closeDetail() {
      this.selectedInsect = null
      document.body.style.overflow = ''
    },
    resetFilters() {
      this.searchQuery = ''
      this.activeCategory = 'all'
    },
    handleImageError(event, insect) {
      console.error(`图片加载失败: ${insect.name} (ID: ${insect.id})，路径: ${insect.image}`)
    },
    handleModalImageError(event) {
      console.error(`详情图片加载失败`)
    }
  }
}
</script>

<style scoped>
/* 基础样式 */
.insect-guide {
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
}

/* 头部样式 */
.header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 60px 20px;
  text-align: center;
  color: white;
  position: relative;
  overflow: hidden;
}

.header::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.05'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
  opacity: 0.5;
}

.header-content {
  position: relative;
  z-index: 1;
  max-width: 800px;
  margin: 0 auto;
}

.title {
  font-size: 2.5rem;
  font-weight: 700;
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
}

.icon {
  font-size: 2.5rem;
}

.subtitle {
  font-size: 1.1rem;
  opacity: 0.9;
  margin-bottom: 40px;
  line-height: 1.6;
}

/* 统计信息 */
.stats {
  display: flex;
  justify-content: center;
  gap: 60px;
  flex-wrap: wrap;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-number {
  font-size: 2.5rem;
  font-weight: 700;
  line-height: 1;
}

.stat-label {
  font-size: 0.9rem;
  opacity: 0.8;
  margin-top: 8px;
}

/* 搜索区域 */
.search-section {
  max-width: 800px;
  margin: -30px auto 40px;
  padding: 0 20px;
  position: relative;
  z-index: 2;
}

.search-box {
  display: flex;
  align-items: center;
  background: white;
  border-radius: 50px;
  padding: 4px 4px 4px 20px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
  margin-bottom: 20px;
}

.search-icon {
  font-size: 1.2rem;
  margin-right: 12px;
  color: #999;
}

.search-input {
  flex: 1;
  border: none;
  outline: none;
  font-size: 1rem;
  padding: 14px 0;
  color: #333;
}

.search-input::placeholder {
  color: #aaa;
}

.clear-btn {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  border: none;
  background: #f0f0f0;
  color: #666;
  font-size: 1.2rem;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.clear-btn:hover {
  background: #e0e0e0;
}

/* 分类筛选 */
.filter-tags {
  display: flex;
  justify-content: center;
  gap: 12px;
  flex-wrap: wrap;
}

.filter-tag {
  padding: 10px 24px;
  border-radius: 25px;
  border: none;
  background: white;
  color: #666;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.filter-tag:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.12);
}

.filter-tag.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

/* 昆虫网格 */
.insect-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 24px;
  padding: 0 40px 60px;
  max-width: 1400px;
  margin: 0 auto;
}

/* 昆虫卡片 */
.insect-card {
  background: white;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
}

.insect-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

.card-image-wrapper {
  position: relative;
  height: 200px;
  overflow: hidden;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
}

.card-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s ease;
}

.insect-card:hover .card-image {
  transform: scale(1.1);
}

.card-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(102, 126, 234, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.insect-card:hover .card-overlay {
  opacity: 1;
}

.view-btn {
  color: white;
  border: 2px solid white;
  padding: 10px 24px;
  border-radius: 25px;
  font-weight: 500;
  transition: all 0.3s;
}

.view-btn:hover {
  background: white;
  color: #667eea;
}

.card-info {
  padding: 20px;
}

.insect-name {
  font-size: 1.2rem;
  font-weight: 600;
  color: #333;
  margin-bottom: 6px;
}

.insect-category {
  display: inline-block;
  padding: 4px 12px;
  background: linear-gradient(135deg, #667eea20 0%, #764ba220 100%);
  color: #667eea;
  font-size: 0.8rem;
  border-radius: 12px;
  font-weight: 500;
}

.card-number {
  position: absolute;
  top: 12px;
  right: 12px;
  background: rgba(255, 255, 255, 0.9);
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: 600;
  color: #667eea;
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 80px 20px;
}

.empty-icon {
  font-size: 4rem;
  margin-bottom: 20px;
  display: block;
}

.empty-state p {
  color: #666;
  font-size: 1.1rem;
  margin-bottom: 20px;
}

.reset-btn {
  padding: 12px 32px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border: none;
  border-radius: 25px;
  font-size: 1rem;
  cursor: pointer;
  transition: all 0.3s;
}

.reset-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
}

/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: 20px;
  backdrop-filter: blur(5px);
}

.modal-content {
  background: white;
  border-radius: 20px;
  max-width: 800px;
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  position: relative;
  animation: modalSlideIn 0.3s ease;
}

@keyframes modalSlideIn {
  from {
    opacity: 0;
    transform: translateY(30px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.modal-close {
  position: absolute;
  top: 16px;
  right: 16px;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: none;
  background: rgba(255, 255, 255, 0.9);
  color: #333;
  font-size: 1.5rem;
  cursor: pointer;
  z-index: 10;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s;
}

.modal-close:hover {
  background: white;
  transform: rotate(90deg);
}

.modal-body {
  display: flex;
  flex-direction: column;
}

.modal-image-wrapper {
  height: 350px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
}

.modal-info {
  padding: 30px;
}

.modal-title {
  font-size: 1.8rem;
  font-weight: 700;
  color: #333;
  margin-bottom: 8px;
}

.modal-category {
  display: inline-block;
  padding: 6px 16px;
  background: linear-gradient(135deg, #667eea20 0%, #764ba220 100%);
  color: #667eea;
  font-size: 0.9rem;
  border-radius: 15px;
  font-weight: 500;
}

.modal-divider {
  height: 1px;
  background: linear-gradient(90deg, transparent, #ddd, transparent);
  margin: 20px 0;
}

.modal-description {
  color: #666;
  line-height: 1.8;
  font-size: 1rem;
  margin-bottom: 24px;
}

.modal-features h4 {
  font-size: 1.1rem;
  color: #333;
  margin-bottom: 12px;
}

.modal-features ul {
  list-style: none;
  padding: 0;
}

.modal-features li {
  padding: 8px 0;
  color: #666;
  padding-left: 24px;
  position: relative;
}

.modal-features li::before {
  content: '✓';
  position: absolute;
  left: 0;
  color: #667eea;
  font-weight: bold;
}

/* 弹窗动画 */
.modal-enter-active,
.modal-leave-active {
  transition: all 0.3s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

/* 页脚 */
.footer {
  text-align: center;
  padding: 40px 20px;
  color: #999;
  font-size: 0.9rem;
  border-top: 1px solid #e0e0e0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .title {
    font-size: 1.8rem;
    flex-direction: column;
    gap: 8px;
  }
  
  .icon {
    font-size: 2rem;
  }
  
  .stats {
    gap: 30px;
  }
  
  .stat-number {
    font-size: 2rem;
  }
  
  .insect-grid {
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
    gap: 16px;
    padding: 0 20px 40px;
  }
  
  .card-image-wrapper {
    height: 150px;
  }
  
  .card-info {
    padding: 14px;
  }
  
  .insect-name {
    font-size: 1rem;
  }
  
  .modal-image-wrapper {
    height: 250px;
  }
  
  .modal-info {
    padding: 20px;
  }
  
  .modal-title {
    font-size: 1.4rem;
  }
}

@media (max-width: 480px) {
  .header {
    padding: 40px 20px;
  }
  
  .insect-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
    padding: 0 16px 40px;
  }
  
  .filter-tags {
    gap: 8px;
  }
  
  .filter-tag {
    padding: 8px 16px;
    font-size: 0.85rem;
  }
}
</style>