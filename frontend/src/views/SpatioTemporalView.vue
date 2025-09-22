<template>
  <div class="spatiotemporal-container">
    <!-- 头部导航 -->
    <div class="spatiotemporal-header">
      <div class="header-left">
        <button @click="goBack" class="back-btn">
          ← 返回数据概览
        </button>
        <h1>时空分析视图</h1>
      </div>
      <div class="header-right">
        <button @click="toggleFilters" class="filter-btn">
          {{ showFilters ? '隐藏筛选' : '显示筛选' }}
        </button>
        <button @click="resetView" class="reset-btn">
          重置视图
        </button>
        <button @click="exportData" class="export-btn">
          导出数据
        </button>
      </div>
    </div>

    <!-- 筛选器面板 -->
    <div class="filters-panel" v-if="showFilters">
      <div class="filters-content">
        <div class="filter-group">
          <label>当前时间范围（由时间轴控制）</label>
          <div class="date-range">
            <input 
              type="date" 
              v-model="dateRange.start" 
              @change="handleDateChange"
              class="date-input"
              readonly
            />
            <span>至</span>
            <input 
              type="date" 
              v-model="dateRange.end" 
              @change="handleDateChange"
              class="date-input"
              readonly
            />
          </div>
        </div>
        
        <div class="filter-group">
          <label>当前省份（由地图控制）</label>
          <select v-model="selectedProvince" @change="handleProvinceChange" class="select-input" disabled>
            <option value="">全部省份</option>
            <option v-for="province in provinces" :key="province" :value="province">
              {{ province }}
            </option>
          </select>
        </div>
        
        <div class="filter-group">
          <label>当前城市（由地图控制）</label>
          <select v-model="selectedCity" @change="handleCityChange" class="select-input" disabled>
            <option value="">全部城市</option>
            <option v-for="city in cities" :key="city" :value="city">
              {{ city }}
            </option>
          </select>
        </div>
        
        <div class="filter-group">
          <label>当前金额范围（由时间轴控制）</label>
          <div class="amount-range">
            <input 
              type="range" 
              v-model="amountRange[0]" 
              :min="0" 
              :max="maxAmount" 
              @input="handleAmountChange"
              class="range-input"
              disabled
            />
            <input 
              type="range" 
              v-model="amountRange[1]" 
              :min="0" 
              :max="maxAmount" 
              @input="handleAmountChange"
              class="range-input"
              disabled
            />
            <div class="amount-display">
              {{ amountRange[0] }}万元 - {{ amountRange[1] }}万元
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 主地图区域 -->
    <div class="map-container">
      <div class="map-header">
        <h3>案例地理分布</h3>
        <div class="map-controls">
          <button @click="resetMapView" class="control-btn">重置视图</button>
        </div>
      </div>
      <div class="map-content">
        <!-- 加载状态 -->
        <div v-if="isLoading" class="loading-state">
          <div class="loading-spinner"></div>
          <p>正在加载地图数据...</p>
        </div>
        
        <!-- 错误状态 -->
        <div v-else-if="errorMessage" class="error-state">
          <div class="error-icon">⚠️</div>
          <p>{{ errorMessage }}</p>
          <button @click="loadData" class="retry-btn">重试</button>
        </div>
        
        <!-- 空数据状态 -->
        <div v-else-if="filteredCases.length === 0" class="empty-state">
          <div class="empty-icon">📊</div>
          <p>暂无数据</p>
          <p class="empty-hint">请调整筛选条件或检查数据源</p>
        </div>
        
        <!-- 地图组件 -->
        <ChinaMap
          v-else
          ref="mapRef"
          :data="filteredCases"
          :selected-province="selectedProvince"
          :selected-city="selectedCity"
          :amount-range="amountRange as [number, number]"
          :time-range="dateRange"
          @province-click="handleProvinceClick"
          @city-click="handleCityClick"
          @case-click="handleCaseClick"
          @map-ready="handleMapReady"
        />
      </div>
      
      <!-- 时间轴筛选器 - 整合到地图容器中 -->
      <div class="timeline-filter">
        <div class="timeline-header">
          <h4>时间筛选</h4>
        </div>
        <div class="timeline-content">
          <TimelineChart
            ref="timelineRef"
            :data="allCases"
            :time-range="dateRange"
            @time-point-click="handleTimePointClick"
            @time-range-change="handleTimeRangeChange"
          />
        </div>
      </div>
    </div>

    <!-- 底部状态栏 -->
    <div class="spatiotemporal-status">
      <div class="status-left">
        <span>总案例数: {{ totalCases }}</span>
        <span>筛选后: {{ filteredCases.length }}</span>
        <span v-if="selectedTimeRange">时间范围: {{ selectedTimeRange }}</span>
      </div>
      <div class="status-right">
        <span>地图模式: 热力图</span>
        <span>最后更新: {{ lastUpdate }}</span>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { DataService } from '../services/dataService.ts'
import ChinaMap from '../components/spatiotemporal/ChinaMap.vue'
import TimelineChart from '../components/spatiotemporal/TimelineChart.vue'
import type { CaseData } from '../types/index.js'

const router = useRouter()

// 组件引用
const timelineRef = ref()
const mapRef = ref()

// 响应式数据
const showFilters = ref(true)
const totalCases = ref(0)
const lastUpdate = ref('')
const isLoading = ref(false)
const errorMessage = ref('')

// 筛选器数据
const dateRange = ref({
  start: '',
  end: ''
})

const selectedProvince = ref('')
const selectedCity = ref('')
const amountRange = ref([0, 100])
const maxAmount = ref(100)

const provinces = ref<string[]>([])
const cities = ref<string[]>([])
const allCases = ref<CaseData[]>([])

// 计算属性 - 筛选后的案例
const filteredCases = computed((): CaseData[] => {
  let filtered = allCases.value

  // 时间范围筛选
  if (dateRange.value.start && dateRange.value.end) {
    filtered = filtered.filter((case_: CaseData) => {
      if (!case_.punishment_date) return false
      const caseDate = new Date(case_.punishment_date).toISOString().split('T')[0]
      return caseDate >= dateRange.value.start && caseDate <= dateRange.value.end
    })
  }

  // 省份筛选
  if (selectedProvince.value) {
    filtered = filtered.filter((case_: CaseData) => case_.province === selectedProvince.value)
  }

  // 城市筛选
  if (selectedCity.value) {
    filtered = filtered.filter((case_: CaseData) => case_.city === selectedCity.value)
  }

  // 处罚金额范围筛选
  const [minAmount, maxAmount] = amountRange.value
  filtered = filtered.filter((case_: CaseData) => {
    const amount = case_.penalty_amount || 0
    return amount >= minAmount && amount <= maxAmount
  })

  return filtered
})

const selectedTimeRange = computed(() => {
  if (dateRange.value.start && dateRange.value.end) {
    return `${dateRange.value.start} 至 ${dateRange.value.end}`
  }
  return ''
})

// 方法
const goBack = () => {
  router.push('/')
}

const toggleFilters = () => {
  showFilters.value = !showFilters.value
}

const resetView = () => {
  // 重置所有筛选器
  dateRange.value = { start: '', end: '' }
  selectedProvince.value = ''
  selectedCity.value = ''
  amountRange.value = [0, maxAmount.value]
  
  // 重置时间轴
  if (timelineRef.value) {
    timelineRef.value.resetTimeline()
  }
  
  // 重置地图
  resetMapView()
  
  console.log('视图已重置')
}

const exportData = () => {
  // TODO: 实现数据导出功能
  console.log('导出数据')
}

const handleDateChange = () => {
  console.log('筛选栏时间范围变化:', dateRange.value)
  // 筛选栏只作为被动显示，不主动筛选
  // 时间轴会控制实际的筛选
}

const handleProvinceChange = () => {
  console.log('筛选栏省份变化:', selectedProvince.value)
  // 筛选栏只作为被动显示，不主动筛选
  // 地图点击会控制实际的筛选
}

const handleCityChange = () => {
  console.log('筛选栏城市变化:', selectedCity.value)
  // 筛选栏只作为被动显示，不主动筛选
  // 地图点击会控制实际的筛选
}

const handleAmountChange = () => {
  console.log('筛选栏金额范围变化:', amountRange.value)
  // 筛选栏只作为被动显示，不主动筛选
  // 时间轴会控制实际的筛选
}

// 地图事件处理
const handleProvinceClick = (province: string) => {
  console.log('地图省份点击:', province)
  // 地图控制筛选 - 主动筛选该省份的案件
  selectedProvince.value = province
  selectedCity.value = '' // 重置城市选择
  
  // 显示该省份的案件列表
  const provinceCases = allCases.value.filter(case_ => case_.province === province)
  console.log(`地图控制：筛选${province}的案件，共${provinceCases.length}个`)
  
  // 可以在这里添加案件列表显示逻辑，比如弹窗或侧边栏
  if (provinceCases.length > 0) {
    alert(`${province}共有 ${provinceCases.length} 个案件\n\n点击地图上的具体案件点可以查看详情`)
  }
}

const handleCityClick = (city: string) => {
  console.log('地图城市点击:', city)
  // 地图控制筛选 - 主动筛选该城市的案件
  selectedCity.value = city
  console.log(`地图控制：筛选${city}的案件`)
}

const handleCaseClick = (caseData: CaseData) => {
  console.log('案例点击:', caseData)
  // 跳转到案例详情页
  router.push(`/case/${caseData.gid}`)
}

const handleMapReady = () => {
  console.log('地图已准备就绪')
}

// 时间轴事件处理
const handleTimePointClick = (date: string, cases: CaseData[]) => {
  console.log('时间点点击:', date, cases.length, '个案例')
  // 时间轴控制地图显示 - 只显示该时间点的案例
  dateRange.value = { start: date, end: date }
  console.log('时间轴控制：只显示', date, '的案例')
  
  // 更新筛选器显示
  updateFilterDisplay()
}

const handleTimeRangeChange = (start: string, end: string) => {
  console.log('时间范围变化:', start, '至', end)
  // 时间轴控制地图显示 - 显示该时间范围内的案例
  dateRange.value = { start, end }
  console.log('时间轴控制：显示', start, '至', end, '的案例')
  
  // 强制更新筛选后的案例
  console.log('筛选后的案例数量:', filteredCases.value.length)
  
  // 更新筛选器显示
  updateFilterDisplay()
  
  // 触发地图重新渲染
  nextTick(() => {
    console.log('地图应该已更新，当前筛选案例数:', filteredCases.value.length)
    // 强制刷新地图
    if (mapRef.value) {
      mapRef.value.updateData()
    }
  })
}

// 更新筛选器显示
const updateFilterDisplay = () => {
  // 计算当前时间范围内的金额范围
  const currentCases = filteredCases.value
  if (currentCases.length > 0) {
    const amounts = currentCases.map(c => c.penalty_amount || 0).filter(a => a > 0)
    if (amounts.length > 0) {
      const minAmount = Math.min(...amounts)
      const maxAmount = Math.max(...amounts)
      amountRange.value = [Math.floor(minAmount), Math.ceil(maxAmount)]
    }
  }
}


const resetMapView = () => {
  console.log('重置地图视图')
  // TODO: 重置地图缩放和位置
}



// 加载数据
const loadData = async () => {
  isLoading.value = true
  errorMessage.value = ''
  
  try {
    const response = await DataService.getCasesOverview()
    allCases.value = response.cases || []
    totalCases.value = allCases.value.length
    
    // 提取省份和城市数据
    if (allCases.value.length > 0) {
      const uniqueProvinces = [...new Set(allCases.value.map((c: CaseData) => c.province).filter(Boolean))]
      provinces.value = uniqueProvinces.sort() as string[]
      
      const uniqueCities = [...new Set(allCases.value.map((c: CaseData) => c.city).filter(Boolean))]
      cities.value = uniqueCities.sort() as string[]
      
      // 计算最大金额用于滑块范围
      const amounts = allCases.value.map((c: CaseData) => c.penalty_amount || 0).filter((a: number) => a > 0)
      if (amounts.length > 0) {
        maxAmount.value = Math.ceil(Math.max(...amounts))
        amountRange.value = [0, maxAmount.value] as [number, number]
      }
    }
    
    lastUpdate.value = new Date().toLocaleTimeString()
    console.log('数据加载成功，共', totalCases.value, '条记录')
  } catch (error) {
    console.error('数据加载失败:', error)
    errorMessage.value = '数据加载失败，请检查网络连接或稍后重试'
  } finally {
    isLoading.value = false
  }
}

// 组件挂载
onMounted(() => {
  loadData()
})
</script>

<style scoped>
/* 基础容器样式 - 参考VAView.vue */
.spatiotemporal-container {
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
.spatiotemporal-header {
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

.back-btn, .filter-btn, .reset-btn, .export-btn {
  padding: 8px 16px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background: white;
  color: #606266;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
}

.back-btn:hover, .filter-btn:hover, .reset-btn:hover, .export-btn:hover {
  background: #409eff;
  color: white;
  border-color: #409eff;
}

/* 筛选器面板样式 */
.filters-panel {
  background: white;
  border-bottom: 1px solid #e4e7ed;
  padding: 20px;
}

.filters-content {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.filter-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.filter-group label {
  font-weight: 600;
  color: #2c3e50;
  font-size: 14px;
}

.date-range {
  display: flex;
  align-items: center;
  gap: 10px;
}

.date-input, .select-input {
  padding: 8px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  font-size: 14px;
  background: #f5f7fa;
  color: #606266;
  cursor: not-allowed;
}

.amount-range {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.range-input {
  width: 100%;
  height: 6px;
  border-radius: 3px;
  background: #e1e5e9;
  outline: none;
  appearance: none;
  -webkit-appearance: none;
}

.range-input:disabled {
  background: #f5f7fa;
  cursor: not-allowed;
}

.range-input::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: #409eff;
  cursor: pointer;
}

.amount-display {
  text-align: center;
  font-weight: 600;
  color: #2c3e50;
  background: #f8f9fa;
  padding: 8px;
  border-radius: 4px;
}

/* 地图容器样式 - 占据主体部分 */
.map-container {
  flex: 1;
  background: white;
  margin: 16px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  min-height: calc(100vh - 120px);
  max-height: calc(100vh - 120px);
}

.map-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #e4e7ed;
  background: #fafafa;
}

.map-header h3 {
  margin: 0;
  font-size: 18px;
  color: #303133;
  font-weight: 300;
}

.map-controls {
  display: flex;
  gap: 10px;
}

.control-btn {
  padding: 6px 12px;
  border: 1px solid #dcdfe6;
  border-radius: 4px;
  background: white;
  color: #606266;
  cursor: pointer;
  font-size: 12px;
  transition: all 0.2s;
}

.control-btn:hover:not(:disabled) {
  background: #409eff;
  color: white;
  border-color: #409eff;
}

.control-btn:disabled {
  background: #f5f7fa;
  color: #c0c4cc;
  cursor: not-allowed;
}

.map-content {
  flex: 1;
  position: relative;
  height: calc(100vh - 400px);
  min-height: 400px;
}

.map-chart {
  width: 100%;
  height: 100%;
  min-height: 400px;
}

/* 时间轴筛选器样式 */
.timeline-filter {
  background: #fafafa;
  border-top: 1px solid #e4e7ed;
  padding: 12px 20px;
  flex-shrink: 0;
}

.timeline-filter .timeline-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0;
  border: none;
  background: transparent;
  margin-bottom: 8px;
}

.timeline-filter .timeline-header h4 {
  margin: 0;
  font-size: 14px;
  color: #606266;
  font-weight: 500;
}

.timeline-filter .timeline-content {
  height: 120px;
  position: relative;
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

.empty-hint {
  font-size: 14px;
  color: #999;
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


/* 状态栏样式 */
.spatiotemporal-status {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: white;
  border-top: 1px solid #e4e7ed;
  font-size: 14px;
  color: #606266;
}

.status-left, .status-right {
  display: flex;
  gap: 20px;
}

/* 响应式设计 */
@media (max-width: 1200px) {
  .filters-content {
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 15px;
  }
  
  .map-container, .timeline-container {
    margin: 12px;
  }
  
  .map-container {
    min-height: calc(100vh - 180px);
    max-height: calc(100vh - 180px);
  }
  
  .map-content {
    height: calc(100vh - 280px);
    min-height: 400px;
  }
}

@media (max-width: 768px) {
  .spatiotemporal-header {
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
  
  .filters-panel {
    padding: 15px;
  }
  
  .filters-content {
    grid-template-columns: 1fr;
    gap: 15px;
  }
  
  .map-container, .timeline-container {
    margin: 8px;
  }
  
  .map-container {
    min-height: calc(100vh - 160px);
    max-height: calc(100vh - 160px);
  }
  
  .map-content {
    height: calc(100vh - 260px);
    min-height: 300px;
  }
  
  .timeline-container {
    height: 150px;
  }
  
  .timeline-content {
    height: 100px;
  }
  
  .spatiotemporal-status {
    flex-direction: column;
    gap: 10px;
    text-align: center;
  }
  
  .status-left, .status-right {
    flex-direction: column;
    gap: 5px;
  }
}
</style>
