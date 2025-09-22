<template>
  <div class="univariate-container">
    <!-- 头部导航 -->
    <div class="univariate-header">
      <div class="header-left">
        <button @click="goBack" class="back-btn">
          ← 返回数据概览
        </button>
        <h1>单变量分析</h1>
      </div>
      <div class="header-right">
        <button @click="resetView" class="reset-btn">
          重置视图
        </button>
      </div>
    </div>

    <!-- 特征选择区域 -->
    <div class="features-panel">
      <h3>选择分析特征</h3>
      <div class="features-grid">
        <button 
          v-for="feature in features" 
          :key="feature.key"
          @click="selectFeature(feature)"
          :class="['feature-btn', { active: selectedFeature?.key === feature.key }]"
        >
          <div class="feature-icon">{{ feature.icon }}</div>
          <div class="feature-name">{{ feature.name }}</div>
          <div class="feature-desc">{{ feature.description }}</div>
        </button>
      </div>
    </div>

    <!-- 图表显示区域 -->
    <div class="chart-container" v-if="selectedFeature">
      <div class="chart-header">
        <h3>{{ selectedFeature.name }} 分析</h3>
        <div class="chart-controls">
          <button @click="refreshChart" class="refresh-btn">刷新</button>
          <button @click="exportChart" class="export-btn">导出</button>
        </div>
      </div>
      
      <!-- 筛选器 -->
      <div class="chart-filters" v-if="chartFilters.length > 0">
        <div class="filter-group" v-for="filter in chartFilters" :key="filter.key">
          <label>{{ filter.label }}</label>
          <select v-model="filter.value" @change="applyFilters" class="filter-select">
            <option value="">{{ filter.placeholder }}</option>
            <option v-for="option in filter.options" :key="option.value" :value="option.value">
              {{ option.label }}
            </option>
          </select>
        </div>
      </div>

      <!-- 辅助信息区域 -->
      <div class="auxiliary-info" v-if="chartData && !isLoading && !errorMessage">
        <div class="info-cards">
          <div class="info-card">
            <div class="info-label">总记录数</div>
            <div class="info-value">{{ chartData.total || 0 }}</div>
          </div>
          <div class="info-card">
            <div class="info-label">唯一值数</div>
            <div class="info-value">{{ chartData.unique_count || 0 }}</div>
          </div>
          <div class="info-card" v-if="selectedFeature?.key === 'violation_types'">
            <div class="info-label">违规类型总数</div>
            <div class="info-value">{{ getViolationTypeCount() }}</div>
          </div>
          <div class="info-card" v-if="selectedFeature?.key === 'violation_keywords'">
            <div class="info-label">关键词总数</div>
            <div class="info-value">{{ getKeywordCount() }}</div>
          </div>
        </div>
      </div>

      <!-- 模式切换器 -->
      <div class="mode-switcher" v-if="selectedFeature?.hasModeSwitch">
        <div class="mode-options">
          <button 
            :class="['mode-btn', { active: isSplitMode }]"
            @click="switchMode(true)"
          >
            拆分模式
          </button>
          <button 
            :class="['mode-btn', { active: !isSplitMode }]"
            @click="switchMode(false)"
          >
            组合模式
          </button>
        </div>
        <div class="mode-description">
          {{ isSplitMode ? '将数组拆分为单个项目统计' : '保持原始组合形式统计' }}
        </div>
      </div>

      <!-- 图表内容 -->
      <div class="chart-content">
        <!-- 加载状态 -->
        <div v-if="isLoading" class="loading-state">
          <div class="loading-spinner"></div>
          <p>正在加载图表数据...</p>
        </div>
        
        <!-- 错误状态 -->
        <div v-else-if="errorMessage" class="error-state">
          <div class="error-icon">⚠️</div>
          <p>{{ errorMessage }}</p>
          <button @click="refreshChart" class="retry-btn">重试</button>
        </div>
        
        <!-- 图表组件 -->
        <div v-else class="chart-wrapper">
          <!-- 条形图 -->
          <BarChart 
            v-if="selectedFeature.chartType === 'bar'"
            :data="chartData"
            :title="selectedFeature.name"
            :filters="chartFilters"
            :isSplitMode="isSplitMode"
            @filter-change="handleFilterChange"
          />
          
          <!-- 饼图 -->
          <PieChart 
            v-else-if="selectedFeature.chartType === 'pie'"
            :data="chartData"
            :title="selectedFeature.name"
            :filters="chartFilters"
            :isSplitMode="isSplitMode"
            @filter-change="handleFilterChange"
          />
          
          <!-- 直方图 -->
          <HistogramChart 
            v-else-if="selectedFeature.chartType === 'histogram'"
            :data="chartData"
            :title="selectedFeature.name"
            :filters="chartFilters"
            @filter-change="handleFilterChange"
          />
          
          <!-- 热力图 -->
          <HeatmapChart 
            v-else-if="selectedFeature.chartType === 'heatmap'"
            :data="chartData"
            :title="selectedFeature.name"
            :filters="chartFilters"
            @filter-change="handleFilterChange"
          />
          
          <!-- 词云图 -->
          <D3WordCloudChart 
            v-else-if="selectedFeature.chartType === 'wordcloud'"
            :data="chartData"
            :title="selectedFeature.name"
            :filters="chartFilters"
            :isSplitMode="isSplitMode"
            @filter-change="handleFilterChange"
          />
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-else class="empty-state">
      <div class="empty-icon">📊</div>
      <h3>选择分析特征</h3>
      <p>点击上方的特征按钮开始单变量分析</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { DataService } from '../services/dataService.ts'
import BarChart from '../components/charts/BarChart.vue'
import PieChart from '../components/charts/PieChart.vue'
import HistogramChart from '../components/charts/HistogramChart.vue'
import HeatmapChart from '../components/charts/HeatmapChart.vue'
import D3WordCloudChart from '../components/charts/D3WordCloudChart.vue'

const router = useRouter()

// 响应式数据
const selectedFeature = ref<any>(null)
const chartData = ref<any>(null)
const chartFilters = ref<any[]>([])
const isLoading = ref(false)
const errorMessage = ref('')
const isSplitMode = ref(true) // 默认使用拆分模式

// 特征定义
const features = ref([
  {
    key: 'enforcement_level',
    name: '执法级别',
    description: '区县级、市地级、省部级分布',
    icon: '🏛️',
    chartType: 'bar'
  },
  {
    key: 'punishment_type',
    name: '处罚类型',
    description: '罚款、没收等处罚方式',
    icon: '⚖️',
    chartType: 'bar'
  },
  {
    key: 'violation_types',
    name: '违规类型',
    description: '违规行为类型分布 + 数量统计',
    icon: '⚠️',
    chartType: 'pie',
    hasModeSwitch: true
  },
  {
    key: 'ad_modality',
    name: '广告模态',
    description: '文字、图片、视频模态',
    icon: '📱',
    chartType: 'pie',
    hasModeSwitch: true
  },
  {
    key: 'province',
    name: '省份分布',
    description: '各省份案件数量',
    icon: '🗺️',
    chartType: 'heatmap'
  },
  {
    key: 'ad_type',
    name: '广告类型',
    description: '软文、短视频等类型',
    icon: '📺',
    chartType: 'bar'
  },
  {
    key: 'product_category',
    name: '产品品类',
    description: '保健食品、化妆品等',
    icon: '🛍️',
    chartType: 'bar'
  },
  {
    key: 'law_articles',
    name: '法律条文',
    description: '广告法条文分布',
    icon: '⚖️',
    chartType: 'bar',
    hasModeSwitch: true
  },
  {
    key: 'violation_keywords',
    name: '违规关键词',
    description: '违规关键词词云 + 数量统计',
    icon: '☁️',
    chartType: 'wordcloud',
    hasModeSwitch: true
  },
  {
    key: 'penalty_amount',
    name: '处罚金额',
    description: '处罚金额分布',
    icon: '💰',
    chartType: 'histogram'
  }
])

// 方法
const goBack = () => {
  router.push('/')
}

const resetView = () => {
  selectedFeature.value = null
  chartData.value = null
  chartFilters.value = []
  errorMessage.value = ''
}

const selectFeature = async (feature: any) => {
  selectedFeature.value = feature
  await loadChartData()
}

const loadChartData = async () => {
  if (!selectedFeature.value) return
  
  isLoading.value = true
  errorMessage.value = ''
  
  try {
    // 获取字段分布数据
    const response = await DataService.getFieldDistribution(selectedFeature.value.key)
    chartData.value = response
    
    // 设置筛选器
    setupChartFilters()
    
    console.log(`加载${selectedFeature.value.name}数据成功:`, chartData.value)
  } catch (error) {
    console.error('加载图表数据失败:', error)
    errorMessage.value = '数据加载失败，请稍后重试'
  } finally {
    isLoading.value = false
  }
}

const setupChartFilters = () => {
  // 根据特征类型设置筛选器
  chartFilters.value = []
  
  // 通用筛选器
  chartFilters.value.push({
    key: 'time_range',
    label: '时间范围',
    placeholder: '全部时间',
    value: '',
    options: [
      { value: '2023', label: '2023年' },
      { value: '2024', label: '2024年' },
      { value: '2025', label: '2025年' }
    ]
  })
  
  // 地理筛选器
  if (['province', 'violation_types', 'ad_modality'].includes(selectedFeature.value.key)) {
    chartFilters.value.push({
      key: 'province',
      label: '省份筛选',
      placeholder: '全部省份',
      value: '',
      options: []
    })
  }
  
  // 执法级别筛选器
  if (['enforcement_level', 'punishment_type'].includes(selectedFeature.value.key)) {
    chartFilters.value.push({
      key: 'enforcement_level',
      label: '执法级别',
      placeholder: '全部级别',
      value: '',
      options: [
        { value: '区/县级', label: '区/县级' },
        { value: '市/地级', label: '市/地级' },
        { value: '省/部级', label: '省/部级' }
      ]
    })
  }
}

const applyFilters = () => {
  loadChartData()
}

const handleFilterChange = (filterKey: string, value: any) => {
  const filter = chartFilters.value.find(f => f.key === filterKey)
  if (filter) {
    filter.value = value
    applyFilters()
  }
}

const refreshChart = () => {
  loadChartData()
}

const exportChart = () => {
  // TODO: 实现图表导出功能
  console.log('导出图表')
}

// 切换模式
const switchMode = (splitMode: boolean) => {
  isSplitMode.value = splitMode
  // 重新加载图表数据
  loadChartData()
}

// 计算违规类型总数
const getViolationTypeCount = () => {
  if (!chartData.value || !chartData.value.distribution) return 0
  
  const typeSet = new Set()
  Object.keys(chartData.value.distribution).forEach(combination => {
    const types = combination.replace(/[\[\]']/g, '').split(', ').filter(t => t.trim())
    types.forEach(type => typeSet.add(type))
  })
  return typeSet.size
}

// 计算关键词总数
const getKeywordCount = () => {
  if (!chartData.value || !chartData.value.distribution) return 0
  
  const keywordSet = new Set()
  Object.keys(chartData.value.distribution).forEach(combination => {
    const keywords = combination.replace(/[\[\]']/g, '').split(', ').filter(k => k.trim())
    keywords.forEach(keyword => keywordSet.add(keyword))
  })
  return keywordSet.size
}

// 组件挂载
onMounted(() => {
  console.log('单变量分析视图已加载')
})
</script>

<style scoped>
/* 基础容器样式 */
.univariate-container {
  width: 100%;
  min-height: calc(100vh - 64px);
  display: flex;
  flex-direction: column;
  background: #f5f7fa;
  margin: 0;
  padding: 0;
  box-sizing: border-box;
  overflow-x: hidden;
  overflow-y: visible;
  position: relative;
}

/* 头部导航样式 */
.univariate-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: white;
  border-bottom: 1px solid #e4e7ed;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 15px;
}

.header-left h1 {
  margin: 0;
  font-size: 24px;
  color: #303133;
  font-weight: 300;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.back-btn, .reset-btn {
  padding: 8px 16px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background: white;
  color: #606266;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
}

.back-btn:hover, .reset-btn:hover {
  background: #409eff;
  color: white;
  border-color: #409eff;
}

/* 特征选择面板 */
.features-panel {
  background: white;
  margin: 16px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  padding: 20px;
}

.features-panel h3 {
  margin: 0 0 20px 0;
  font-size: 18px;
  color: #303133;
  font-weight: 500;
}

.features-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 16px;
}

.feature-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px 16px;
  border: 2px solid #e4e7ed;
  border-radius: 8px;
  background: white;
  cursor: pointer;
  transition: all 0.3s;
  text-align: center;
}

.feature-btn:hover {
  border-color: #409eff;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.15);
  transform: translateY(-2px);
}

.feature-btn.active {
  border-color: #409eff;
  background: #f0f9ff;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.2);
}

.feature-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

.feature-name {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.feature-desc {
  font-size: 12px;
  color: #909399;
  line-height: 1.4;
}

/* 图表容器 */
.chart-container {
  flex: 1;
  background: white;
  margin: 0 16px 16px 16px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.chart-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #e4e7ed;
  background: #fafafa;
}

.chart-header h3 {
  margin: 0;
  font-size: 18px;
  color: #303133;
  font-weight: 500;
}

.chart-controls {
  display: flex;
  gap: 10px;
}

.refresh-btn, .export-btn {
  padding: 6px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background: white;
  color: #606266;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.2s;
}

.refresh-btn:hover, .export-btn:hover {
  background: #409eff;
  color: white;
  border-color: #409eff;
}

/* 模式切换器 */
.mode-switcher {
  padding: 16px 20px;
  border-bottom: 1px solid #e4e7ed;
  background: #f8f9fa;
}

.mode-options {
  display: flex;
  gap: 8px;
  margin-bottom: 8px;
}

.mode-btn {
  padding: 8px 16px;
  border: 1px solid #dcdfe6;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.mode-btn:hover {
  border-color: #409eff;
  color: #409eff;
}

.mode-btn.active {
  background: #409eff;
  border-color: #409eff;
  color: white;
}

.mode-description {
  font-size: 12px;
  color: #666;
}

/* 辅助信息区域 */
.auxiliary-info {
  padding: 16px 20px;
  border-bottom: 1px solid #e4e7ed;
  background: #f8f9fa;
}

.info-cards {
  display: flex;
  gap: 20px;
  flex-wrap: wrap;
}

.info-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px 16px;
  background: white;
  border-radius: 6px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
  min-width: 100px;
}

.info-label {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.info-value {
  font-size: 18px;
  font-weight: 600;
  color: #409eff;
}

/* 筛选器 */
.chart-filters {
  display: flex;
  gap: 20px;
  padding: 16px 20px;
  border-bottom: 1px solid #e4e7ed;
  background: #f8f9fa;
  flex-wrap: wrap;
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 150px;
}

.filter-group label {
  font-size: 12px;
  color: #606266;
  font-weight: 500;
}

.filter-select {
  padding: 6px 10px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  font-size: 12px;
  background: white;
}

/* 图表内容 */
.chart-content {
  flex: 1;
  position: relative;
  min-height: 400px;
}

.chart-wrapper {
  width: 100%;
  height: 100%;
  min-height: 400px;
}

/* 状态样式 */
.loading-state, .error-state, .empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  min-height: 400px;
  color: #666;
  text-align: center;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #409eff;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 16px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.error-icon, .empty-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.error-state p, .empty-state p {
  margin: 8px 0;
  font-size: 16px;
}

.retry-btn {
  padding: 8px 16px;
  background: #409eff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  margin-top: 16px;
  transition: background 0.2s;
}

.retry-btn:hover {
  background: #337ecc;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .features-grid {
    grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  }
  
  .chart-container {
    margin: 0 12px 12px 12px;
  }
}

@media (max-width: 768px) {
  .univariate-header {
    padding: 10px 15px;
    flex-direction: column;
    gap: 10px;
    align-items: stretch;
  }
  
  .header-left, .header-right {
    justify-content: center;
  }
  
  .header-left h1 {
    font-size: 20px;
  }
  
  .features-panel {
    margin: 8px;
    padding: 15px;
  }
  
  .features-grid {
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
    gap: 12px;
  }
  
  .chart-container {
    margin: 0 8px 8px 8px;
  }
  
  .chart-filters {
    flex-direction: column;
    gap: 12px;
  }
  
  .filter-group {
    min-width: auto;
  }
}
</style>