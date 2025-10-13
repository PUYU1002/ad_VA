<template>
  <div class="multivariate-container">
    <!-- 页面头部 -->
    <div class="multivariate-header">
      <button @click="goBack" class="back-btn">
        ← 返回
      </button>
      <h1>多变量交叉分析</h1>
      <div class="header-actions">
        <button @click="resetView" class="reset-btn">重置</button>
        <button @click="exportAnalysis" class="export-btn">导出</button>
      </div>
    </div>

    <!-- 时间轴筛选器 -->
    <div class="time-filter-section">
      <div class="time-filter-header">
        <h3>时间筛选</h3>
        <div class="time-controls">
          <button 
            :class="['time-btn', { active: timeRange === 'all' }]"
            @click="setTimeRange('all')"
          >
            全部时间
          </button>
          <button 
            :class="['time-btn', { active: timeRange === 'year' }]"
            @click="setTimeRange('year')"
          >
            按年
          </button>
          <button 
            :class="['time-btn', { active: timeRange === 'month' }]"
            @click="setTimeRange('month')"
          >
            按月
          </button>
        </div>
      </div>
      <div class="time-slider-container">
        <div class="time-slider-wrapper">
          <input 
            type="range" 
            v-model="timeRangeStart" 
            :min="0" 
            :max="100" 
            class="time-slider"
            @input="onTimeRangeChange"
          />
          <input 
            type="range" 
            v-model="timeRangeEnd" 
            :min="0" 
            :max="100" 
            class="time-slider"
            @input="onTimeRangeChange"
          />
        </div>
        <div class="time-labels">
          <span>{{ formatTimeLabel(timeRangeStart) }}</span>
          <span>{{ formatTimeLabel(timeRangeEnd) }}</span>
        </div>
      </div>
    </div>

    <!-- 自选探索区域 -->
    <div class="custom-analysis-section">
      <h2>自选多变量探索</h2>
      <div class="custom-analysis-panel">
        <div class="field-selector">
          <div class="field-group">
            <label>选择第一个字段：</label>
            <select v-model="customField1" class="field-select">
              <option value="">请选择字段</option>
              <option 
                v-for="field in availableFields" 
                :key="field.key" 
                :value="field.key"
              >
                {{ field.name }}
              </option>
            </select>
          </div>
          <div class="field-group">
            <label>选择第二个字段：</label>
            <select v-model="customField2" class="field-select">
              <option value="">请选择字段</option>
              <option 
                v-for="field in availableFields" 
                :key="field.key" 
                :value="field.key"
                :disabled="field.key === customField1"
              >
                {{ field.name }}
              </option>
            </select>
          </div>
          <button 
            @click="startCustomAnalysis" 
            :disabled="!customField1 || !customField2"
            class="analyze-btn"
          >
            开始分析
          </button>
        </div>
      </div>
    </div>

    <!-- 预设分析区域 -->
    <div class="preset-analysis-section">
      <h2>预设分析</h2>
      <div class="analysis-cards">
        <div 
          v-for="analysis in presetAnalyses" 
          :key="analysis.id"
          :class="['analysis-card', { active: selectedAnalysis?.id === analysis.id }]"
          @click="selectAnalysis(analysis)"
        >
          <div class="card-icon">{{ analysis.icon }}</div>
          <div class="card-content">
            <h3>{{ analysis.name }}</h3>
            <p>{{ analysis.description }}</p>
            <div class="card-tags">
              <span v-for="field in analysis.fields" :key="field" class="field-tag">
                {{ getFieldDisplayName(field) }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 分析结果区域 -->
    <div class="analysis-result-section" v-if="selectedAnalysis">
      <div class="result-header">
        <h3>{{ selectedAnalysis.name }}</h3>
        <div class="result-controls">
          <select v-model="selectedChartType" class="chart-type-select">
            <option 
              v-for="chartType in getAvailableChartTypes(selectedAnalysis)" 
              :key="chartType"
              :value="chartType"
            >
              {{ getChartTypeName(chartType) }}
            </option>
          </select>
          <button @click="refreshAnalysis" class="refresh-btn">刷新</button>
        </div>
      </div>

      <!-- 加载状态 -->
      <div v-if="isLoading" class="loading-state">
        <div class="loading-spinner"></div>
        <p>正在分析数据...</p>
      </div>

      <!-- 错误状态 -->
      <div v-else-if="errorMessage" class="error-state">
        <div class="error-icon">⚠️</div>
        <p>{{ errorMessage }}</p>
        <button @click="refreshAnalysis" class="retry-btn">重试</button>
      </div>

      <!-- 图表区域 -->
      <div v-else class="chart-container">
        <!-- 桑基图 -->
        <SankeyChart 
          v-if="selectedChartType === 'sankey'"
          :data="analysisData"
          :title="selectedAnalysis.name"
        />
        
        <!-- 散点图 -->
        <ScatterChart 
          v-else-if="selectedChartType === 'scatter'"
          :data="analysisData"
          :title="selectedAnalysis.name"
        />
        
        <!-- 条形图 -->
        <BarChart 
          v-else-if="selectedChartType === 'bar'"
          :data="analysisData"
          :title="selectedAnalysis.name"
        />
        
        <!-- 饼图 -->
        <PieChart 
          v-else-if="selectedChartType === 'pie'"
          :data="analysisData"
          :title="selectedAnalysis.name"
        />
        
        <!-- 箱线图 -->
        <BoxplotChart 
          v-else-if="selectedChartType === 'boxplot'"
          :data="analysisData"
          :title="selectedAnalysis.name"
        />
      </div>

      <!-- 统计信息 -->
      <div class="statistics-panel" v-if="analysisData">
        <h4>统计信息</h4>
        <div class="stats-grid">
          <div class="stat-item">
            <span class="stat-label">总记录数</span>
            <span class="stat-value">{{ analysisData.total || 0 }}</span>
          </div>
          <div class="stat-item">
            <span class="stat-label">唯一组合数</span>
            <span class="stat-value">{{ analysisData.unique_combinations || 0 }}</span>
          </div>
          <div class="stat-item" v-if="analysisData.correlation">
            <span class="stat-label">相关性</span>
            <span class="stat-value">{{ analysisData.correlation.toFixed(3) }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <div v-else class="empty-state">
      <div class="empty-icon">📊</div>
      <h3>选择分析类型</h3>
      <p>从上方选择一个预设分析开始探索数据关系</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { DataService } from '../services/dataService.ts'
import SankeyChart from '../components/charts/SankeyChart.vue'
import ScatterChart from '../components/charts/ScatterChart.vue'
import BarChart from '../components/charts/BarChart.vue'
import PieChart from '../components/charts/PieChart.vue'
import BoxplotChart from '../components/charts/BoxplotChart.vue'

const router = useRouter()

// 响应式数据
const selectedAnalysis = ref<any>(null)
const selectedChartType = ref('sankey')
const analysisData = ref<any>(null)
const isLoading = ref(false)
const errorMessage = ref('')

// 时间筛选相关
const timeRange = ref('all')
const timeRangeStart = ref(0)
const timeRangeEnd = ref(100)
const timeRangeMin = ref(0)

// 自选探索相关
const customField1 = ref('')
const customField2 = ref('')
const availableFields = ref([
  { key: 'enforcement_level', name: '执法级别' },
  { key: 'punishment_type', name: '处罚类型' },
  { key: 'violation_types', name: '违规类型' },
  { key: 'ad_type', name: '广告类型' },
  { key: 'ad_modality', name: '广告模态' },
  { key: 'product_category', name: '产品品类' },
  { key: 'law_articles', name: '法律条文' },
  { key: 'violation_keywords', name: '违规关键词' },
  { key: 'penalty_amount', name: '处罚金额' },
  { key: 'province', name: '省份' },
  { key: 'city', name: '城市' }
])

// 预设分析配置
const presetAnalyses = ref([
  {
    id: 'violation-penalty',
    name: '违规-处罚分析',
    description: '分析违规类型与处罚类型的关系',
    icon: '⚖️',
    fields: ['violation_types', 'punishment_type'],
    chartType: 'sankey',
    priority: 'high'
  },
  {
    id: 'ad-violation',
    name: '广告-违规分析',
    description: '分析广告类型与违规类型的关系',
    icon: '📺',
    fields: ['ad_type', 'violation_types'],
    chartType: 'heatmap',
    priority: 'high'
  },
  {
    id: 'modality-keywords',
    name: '模态-关键词分析',
    description: '分析广告模态与违规关键词的关系',
    icon: '📱',
    fields: ['ad_modality', 'violation_keywords'],
    chartType: 'scatter',
    priority: 'medium'
  },
  {
    id: 'law-penalty',
    name: '法律-处罚分析',
    description: '分析法律条文与处罚金额的关系',
    icon: '📜',
    fields: ['law_articles', 'penalty_amount'],
    chartType: 'boxplot',
    priority: 'high'
  },
  {
    id: 'enforcement-penalty',
    name: '执法-处罚分析',
    description: '分析执法级别与处罚类型的关系',
    icon: '🏛️',
    fields: ['enforcement_level', 'punishment_type'],
    chartType: 'parallel',
    priority: 'medium'
  },
  {
    id: 'product-violation',
    name: '产品-违规分析',
    description: '分析产品品类与违规类型的关系',
    icon: '🛍️',
    fields: ['product_category', 'violation_types'],
    chartType: 'heatmap',
    priority: 'medium'
  }
])

// 字段显示名称映射
const fieldDisplayNames = {
  'violation_types': '违规类型',
  'punishment_type': '处罚类型',
  'ad_type': '广告类型',
  'ad_modality': '广告模态',
  'violation_keywords': '违规关键词',
  'law_articles': '法律条文',
  'penalty_amount': '处罚金额',
  'enforcement_level': '执法级别',
  'product_category': '产品品类'
}

// 计算属性
const timeRangeMax = computed(() => {
  // 这里应该根据实际数据计算时间范围
  return 100
})

// 方法
const goBack = () => {
  router.push('/')
}

const resetView = () => {
  selectedAnalysis.value = null
  analysisData.value = null
  errorMessage.value = ''
  timeRange.value = 'all'
  timeRangeStart.value = 0
  timeRangeEnd.value = 100
}

const exportAnalysis = () => {
  // TODO: 实现分析结果导出
  console.log('导出分析结果')
}

const setTimeRange = (range: string) => {
  timeRange.value = range
  loadAnalysisData()
}

const onTimeRangeChange = () => {
  // 确保开始值不大于结束值
  if (timeRangeStart.value > timeRangeEnd.value) {
    timeRangeStart.value = timeRangeEnd.value
  }
  // 确保结束值不小于开始值
  if (timeRangeEnd.value < timeRangeStart.value) {
    timeRangeEnd.value = timeRangeStart.value
  }
  loadAnalysisData()
}

const formatTimeLabel = (value: number) => {
  // 这里应该根据实际时间数据格式化
  return `2023-${String(value).padStart(2, '0')}`
}

const selectAnalysis = (analysis: any) => {
  selectedAnalysis.value = analysis
  selectedChartType.value = getAvailableChartTypes(analysis)[0] // 选择第一个可用的图表类型
  loadAnalysisData()
}

// 根据分析类型获取可用的图表类型
const getAvailableChartTypes = (analysis: any) => {
  const availableTypes = []
  
  // 根据字段类型决定可用的图表类型
  if (analysis.fields.includes('penalty_amount')) {
    // 包含处罚金额的分析，只支持箱线图
    availableTypes.push('boxplot')
  } else if (analysis.fields.some((field: string) => 
    ['violation_types', 'ad_type', 'ad_modality', 'law_articles', 'violation_keywords'].includes(field)
  )) {
    // 包含JSON字段的分析，只支持桑基图
    availableTypes.push('sankey')
  } else {
    // 常规字段分析，支持散点图、条形图、饼图
    availableTypes.push('scatter', 'bar', 'pie')
  }
  
  return availableTypes
}

// 获取图表类型的中文名称
const getChartTypeName = (chartType: string) => {
  const chartTypeNames = {
    'sankey': '桑基图',
    'scatter': '散点图',
    'bar': '条形图',
    'pie': '饼图',
    'boxplot': '箱线图'
  }
  return chartTypeNames[chartType as keyof typeof chartTypeNames] || chartType
}

const loadAnalysisData = async () => {
  if (!selectedAnalysis.value) return

  isLoading.value = true
  errorMessage.value = ''

  try {
    // 构建时间筛选参数
    const filters: any = {}
    
    if (timeRange.value === 'year') {
      // 按年筛选
      filters.year = '2023' // 可以根据实际数据调整
    } else if (timeRange.value === 'month') {
      // 按月筛选
      filters.month = '01' // 可以根据实际数据调整
    } else if (timeRange.value === 'all') {
      // 全部时间，不添加时间筛选
    }
    
    // 添加自定义时间范围筛选
    if (timeRangeStart.value > 0 || timeRangeEnd.value < 100) {
      filters.timeRange = {
        start: timeRangeStart.value,
        end: timeRangeEnd.value
      }
    }

    // 调用后端API获取交叉分析数据
    const response = await DataService.getCrossRelationshipAnalysis(
      selectedAnalysis.value.fields,
      filters
    )
    
    analysisData.value = response
    console.log('分析数据加载成功:', analysisData.value)
  } catch (error) {
    console.error('加载分析数据失败:', error)
    errorMessage.value = '数据加载失败，请稍后重试'
  } finally {
    isLoading.value = false
  }
}

const refreshAnalysis = () => {
  loadAnalysisData()
}

const getFieldDisplayName = (field: string) => {
  return fieldDisplayNames[field as keyof typeof fieldDisplayNames] || field
}

// 开始自选分析
const startCustomAnalysis = () => {
  if (!customField1.value || !customField2.value) return
  
  // 创建自定义分析对象
  const customAnalysis = {
    id: 'custom',
    name: `${getFieldDisplayName(customField1.value)} × ${getFieldDisplayName(customField2.value)}`,
    description: '自定义交叉分析',
    icon: '🔍',
    fields: [customField1.value, customField2.value],
    chartType: 'sankey',
    priority: 'custom'
  }
  
  selectedAnalysis.value = customAnalysis
  selectedChartType.value = getAvailableChartTypes(customAnalysis)[0]
  loadAnalysisData()
}

// 组件挂载
onMounted(() => {
  console.log('多变量分析视图已加载')
})
</script>

<style scoped>
.multivariate-container {
  min-height: calc(100vh - 64px);
  padding: 20px;
  background: #f8f9fa;
  box-sizing: border-box;
  overflow-x: hidden;
  overflow-y: visible;
}

.multivariate-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 24px;
  padding: 16px 24px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.multivariate-header h1 {
  margin: 0;
  font-size: 24px;
  font-weight: 600;
  color: #333;
}

.back-btn {
  padding: 8px 16px;
  border: 1px solid #dcdfe6;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.back-btn:hover {
  border-color: #409eff;
  color: #409eff;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.reset-btn, .export-btn {
  padding: 8px 16px;
  border: 1px solid #dcdfe6;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.reset-btn:hover, .export-btn:hover {
  border-color: #409eff;
  color: #409eff;
}

.export-btn {
  background: #409eff;
  color: white;
  border-color: #409eff;
}

.export-btn:hover {
  background: #66b1ff;
}

/* 时间筛选器 */
.time-filter-section {
  margin-bottom: 24px;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.time-filter-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.time-filter-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.time-controls {
  display: flex;
  gap: 8px;
}

.time-btn {
  padding: 6px 12px;
  border: 1px solid #dcdfe6;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.3s;
}

.time-btn:hover {
  border-color: #409eff;
  color: #409eff;
}

.time-btn.active {
  background: #409eff;
  color: white;
  border-color: #409eff;
}

.time-slider-container {
  position: relative;
}

.time-slider-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
}

.time-slider {
  flex: 1;
  height: 6px;
  border-radius: 3px;
  background: #e4e7ed;
  outline: none;
  -webkit-appearance: none;
  appearance: none;
}

.time-slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #409eff;
  cursor: pointer;
}

.time-labels {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
  font-size: 12px;
  color: #666;
}

/* 自选探索区域 */
.custom-analysis-section {
  margin-bottom: 24px;
  padding: 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.custom-analysis-section h2 {
  margin: 0 0 16px 0;
  font-size: 20px;
  color: #333;
}

.custom-analysis-panel {
  background: #f8f9fa;
  padding: 16px;
  border-radius: 6px;
}

.field-selector {
  display: flex;
  align-items: end;
  gap: 16px;
  flex-wrap: wrap;
}

.field-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
  min-width: 200px;
}

.field-group label {
  font-size: 14px;
  font-weight: 500;
  color: #333;
}

.field-select {
  padding: 8px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background: white;
  font-size: 14px;
  transition: border-color 0.3s;
}

.field-select:focus {
  outline: none;
  border-color: #409eff;
}

.field-select:disabled {
  background: #f5f7fa;
  color: #c0c4cc;
}

.analyze-btn {
  padding: 8px 20px;
  background: #409eff;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: background 0.3s;
  height: 36px;
}

.analyze-btn:hover:not(:disabled) {
  background: #66b1ff;
}

.analyze-btn:disabled {
  background: #c0c4cc;
  cursor: not-allowed;
}

/* 预设分析区域 */
.preset-analysis-section {
  margin-bottom: 24px;
}

.preset-analysis-section h2 {
  margin: 0 0 16px 0;
  font-size: 20px;
  color: #333;
}

.analysis-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}

.analysis-card {
  display: flex;
  align-items: center;
  padding: 16px;
  background: white;
  border: 2px solid #e4e7ed;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.analysis-card:hover {
  border-color: #409eff;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.15);
}

.analysis-card.active {
  border-color: #409eff;
  background: #f0f9ff;
}

.card-icon {
  font-size: 32px;
  margin-right: 16px;
}

.card-content h3 {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: #333;
}

.card-content p {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #666;
  line-height: 1.4;
}

.card-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.field-tag {
  padding: 2px 8px;
  background: #f0f2f5;
  border-radius: 12px;
  font-size: 12px;
  color: #666;
}

/* 分析结果区域 */
.analysis-result-section {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
}

.result-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  border-bottom: 1px solid #e4e7ed;
  background: #f8f9fa;
}

.result-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.result-controls {
  display: flex;
  align-items: center;
  gap: 12px;
}

.chart-type-select {
  padding: 6px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background: white;
  font-size: 14px;
}

.refresh-btn {
  padding: 6px 12px;
  border: 1px solid #dcdfe6;
  background: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.refresh-btn:hover {
  border-color: #409eff;
  color: #409eff;
}

/* 图表容器 */
.chart-container {
  padding: 20px;
  min-height: 400px;
}

/* 统计信息面板 */
.statistics-panel {
  padding: 20px 24px;
  border-top: 1px solid #e4e7ed;
  background: #f8f9fa;
}

.statistics-panel h4 {
  margin: 0 0 16px 0;
  font-size: 16px;
  color: #333;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 16px;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px;
  background: white;
  border-radius: 6px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.1);
}

.stat-label {
  font-size: 12px;
  color: #666;
  margin-bottom: 4px;
}

.stat-value {
  font-size: 18px;
  font-weight: 600;
  color: #409eff;
}

/* 加载和错误状态 */
.loading-state, .error-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  min-height: 300px;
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

.error-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.retry-btn {
  padding: 8px 16px;
  border: 1px solid #409eff;
  background: #409eff;
  color: white;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.retry-btn:hover {
  background: #66b1ff;
}

/* 空状态 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 16px;
}

.empty-state h3 {
  margin: 0 0 8px 0;
  font-size: 18px;
  color: #333;
}

.empty-state p {
  margin: 0;
  font-size: 14px;
  color: #666;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .multivariate-container {
    padding: 12px;
  }
  
  .multivariate-header {
    flex-direction: column;
    gap: 12px;
    align-items: stretch;
  }
  
  .analysis-cards {
    grid-template-columns: 1fr;
  }
  
  .result-header {
    flex-direction: column;
    gap: 12px;
    align-items: stretch;
  }
  
  .stats-grid {
    grid-template-columns: 1fr;
  }
}
</style>