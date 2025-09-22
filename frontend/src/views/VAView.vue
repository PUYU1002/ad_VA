<template>
  <div class="va-container">
    <!-- 头部导航 -->
    <div class="va-header">
      <div class="header-left">
        <el-button @click="goBack" size="small" type="primary">
          返回数据概览
        </el-button>
        <h1>可视化分析中心</h1>
      </div>
      <div class="header-right">
        <el-badge :value="selectedCases.length" class="case-count-badge">
          <el-button size="small" @click="showCaseList = !showCaseList">
            已选案例
          </el-button>
        </el-badge>
        <el-button size="small" @click="resetFilters">
          重置筛选
        </el-button>
      </div>
    </div>

    <!-- 左侧控制面板 -->
    <div class="va-sidebar" v-if="showCaseList">
      <div class="sidebar-header">
        <h3>案例列表 ({{ selectedCases.length }})</h3>
        <el-button @click="showCaseList = false" size="small" text>
          ×
        </el-button>
      </div>
      <div class="case-list">
        <div 
          v-for="case_ in selectedCases" 
          :key="case_.punishment_id"
          class="case-item"
          @click="selectCase(case_)"
          :class="{ active: selectedCase?.punishment_id === case_.punishment_id }"
        >
          <div class="case-id">{{ case_.punishment_id }}</div>
          <div class="case-platform">{{ case_.platform }}</div>
          <div class="case-amount">{{ formatAmount(case_.punishment_amount_yuan) }}</div>
        </div>
      </div>
    </div>

    <!-- 主可视化区域 -->
    <div class="va-main" :class="{ 'with-sidebar': showCaseList }">
      <!-- 2x2 网格布局 -->
      <div class="visualization-grid">
        <!-- 左上：金额分布 -->
        <div class="chart-panel">
          <AmountChart 
            :data="filteredData" 
            @caseClick="handleCaseClick"
          />
        </div>

        <!-- 右上：平台分布 -->
        <div class="chart-panel">
                  <PlatformChart 
          :data="filteredData" 
          @platformFilter="handlePlatformFilter"
          @platformDrillDown="handlePlatformDrillDown"
        />
        </div>

        <!-- 左下：违规类型分析 -->
        <div class="chart-panel">
                  <ViolationChart 
          :data="filteredData" 
          @violationFilter="handleViolationFilter"
          @violationDrillDown="handleViolationDrillDown"
        />
        </div>

        <!-- 右下：产品品类流向 -->
        <div class="chart-panel">
          <CategoryFlow 
            :data="filteredData" 
            @categoryClick="handleCategoryClick"
          />
        </div>
      </div>

      <!-- 底部状态栏 -->
      <div class="va-status">
        <div class="status-left">
          <span>总案例数: {{ selectedCases.length }}</span>
          <span>筛选后: {{ filteredData.length }}</span>
          <span v-if="selectedCase">当前选中: {{ selectedCase.punishment_id }}</span>
        </div>
        <div class="status-right">
          <el-button size="small" @click="exportData">导出数据</el-button>
          <el-button size="small" @click="resetView">重置视图</el-button>
        </div>
      </div>
    </div>

    <!-- 案例详情弹窗 -->
    <el-dialog
      v-model="showCaseDetail"
      title="案例详情"
      width="800px"
      :before-close="closeCaseDetail"
      :z-index="2000"
      append-to-body
    >
      <div v-if="selectedCase" class="case-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="处罚ID">{{ selectedCase.punishment_id }}</el-descriptions-item>
          <el-descriptions-item label="平台">{{ selectedCase.platform }}</el-descriptions-item>
          <el-descriptions-item label="广告主">{{ selectedCase.advertiser }}</el-descriptions-item>
          <el-descriptions-item label="被处罚实体">{{ selectedCase.punished_entity }}</el-descriptions-item>
          <el-descriptions-item label="处罚金额">{{ formatAmount(selectedCase.punishment_amount_yuan) }}</el-descriptions-item>
          <el-descriptions-item label="违规类型">{{ selectedCase.violation_type }}</el-descriptions-item>
          <el-descriptions-item label="产品品类">{{ selectedCase.product_category }}</el-descriptions-item>
          <el-descriptions-item label="广告类型">{{ selectedCase.ad_type }}</el-descriptions-item>
          <el-descriptions-item label="模态类型">{{ selectedCase.modality_string }}</el-descriptions-item>
          <el-descriptions-item label="违规关键词" :span="2">
            <el-tag 
              v-for="keyword in selectedCase.violation_keywords" 
              :key="keyword"
              size="small"
              style="margin-right: 5px; margin-bottom: 5px;"
            >
              {{ keyword }}
            </el-tag>
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useCaseStore } from '../stores/counter'
import { ElButton, ElBadge, ElDialog, ElDescriptions, ElDescriptionsItem, ElTag } from 'element-plus'
import AmountChart from '../components/va/AmountChart.vue'
import PlatformChart from '../components/va/PlatformChart.vue'
import ViolationChart from '../components/va/ViolationChart.vue'
import CategoryFlow from '../components/va/CategoryFlow.vue'

const router = useRouter()
const caseStore = useCaseStore()

// 响应式数据
const showCaseList = ref(false)
const selectedCase = ref(null)
const showCaseDetail = ref(false)
const activeFilters = ref({
  platforms: [],
  violations: [],
  categories: []
})

// 计算属性
const selectedCases = computed(() => caseStore.selectedCases || [])
const filteredData = computed(() => {
  let filtered = selectedCases.value

  // 应用平台筛选
  if (activeFilters.value.platforms.length > 0) {
    filtered = filtered.filter(case_ => 
      activeFilters.value.platforms.includes(case_.platform)
    )
  }

  // 应用违规类型筛选
  if (activeFilters.value.violations.length > 0) {
    filtered = filtered.filter(case_ => 
      activeFilters.value.violations.some(violation => 
        case_.violation_keywords?.includes(violation)
      )
    )
  }

  // 应用品类筛选
  if (activeFilters.value.categories.length > 0) {
    filtered = filtered.filter(case_ => 
      activeFilters.value.categories.includes(case_.product_category)
    )
  }

  return filtered
})

// 方法
const goBack = () => {
  router.push('/')
}

const selectCase = (case_) => {
  selectedCase.value = case_
  showCaseDetail.value = true
}

const closeCaseDetail = () => {
  showCaseDetail.value = false
  selectedCase.value = null
}

const formatAmount = (amount) => {
  if (!amount) return '¥0'
  return new Intl.NumberFormat('zh-CN', {
    style: 'currency',
    currency: 'CNY',
    minimumFractionDigits: 0
  }).format(amount)
}

const resetFilters = () => {
  activeFilters.value = {
    platforms: [],
    violations: [],
    categories: []
  }
  ElMessage.success('筛选已重置')
}

const resetView = () => {
  resetFilters()
  selectedCase.value = null
  showCaseDetail.value = false
  ElMessage.success('视图已重置')
}

const exportData = () => {
  const dataStr = JSON.stringify(filteredData.value, null, 2)
  const dataBlob = new Blob([dataStr], { type: 'application/json' })
  const url = URL.createObjectURL(dataBlob)
  const link = document.createElement('a')
  link.href = url
  link.download = `advertisement_violations_${new Date().toISOString().split('T')[0]}.json`
  link.click()
  URL.revokeObjectURL(url)
  ElMessage.success('数据导出成功')
}

// 事件处理
const handleCaseClick = (case_) => {
  selectCase(case_)
}

// 平台筛选 - 只做UI反馈，不实际筛选数据
const handlePlatformFilter = ({ platform, visible }) => {
  ElMessage.success(`平台 ${platform} ${visible ? '显示' : '隐藏'}`)
}

// 平台下钻
const handlePlatformDrillDown = ({ platform }) => {
  // 筛选出该平台的所有案例
  const platformCases = filteredData.value.filter(case_ => case_.platform === platform)
  if (platformCases.length > 0) {
    selectedCase.value = platformCases[0]
    showCaseDetail.value = true
    ElMessage.info(`查看平台 "${platform}" 的详细信息`)
  }
}

// 违规类型筛选 - 只做UI反馈，不实际筛选数据
const handleViolationFilter = ({ violation, visible }) => {
  ElMessage.success(`违规类型 ${violation} ${visible ? '显示' : '隐藏'}`)
}

// 违规类型下钻
const handleViolationDrillDown = ({ violation }) => {
  // 筛选出包含该违规类型的所有案例
  const violationCases = filteredData.value.filter(case_ => 
    case_.violation_keywords && case_.violation_keywords.includes(violation)
  )
  if (violationCases.length > 0) {
    selectedCase.value = violationCases[0]
    showCaseDetail.value = true
    ElMessage.info(`查看违规类型 "${violation}" 的详细信息`)
  }
}

// 品类筛选 - 只做UI反馈，不实际筛选数据
const handleCategoryClick = (category, visible) => {
  ElMessage.success(`品类 ${category} ${visible ? '显示' : '隐藏'}`)
}

// 组件挂载
onMounted(() => {
  if (selectedCases.value.length === 0) {
    ElMessage.warning('没有选中的案例，请先返回数据概览页面选择案例')
    router.push('/')
  }
})
</script>

<style scoped>
.va-container {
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

.va-header {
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
}

.header-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.case-count-badge {
  margin-right: 10px;
}

.va-sidebar {
  position: fixed;
  left: 0;
  top: 64px;
  width: 300px;
  height: calc(100vh - 64px);
  background: white;
  border-right: 1px solid #e4e7ed;
  z-index: 1000;
  display: flex;
  flex-direction: column;
  overflow-y: auto;
}

.sidebar-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  border-bottom: 1px solid #e4e7ed;
}

.sidebar-header h3 {
  margin: 0;
  font-size: 16px;
  color: #303133;
}

.case-list {
  flex: 1;
  overflow-y: auto;
  padding: 10px;
}

.case-item {
  padding: 12px;
  margin-bottom: 8px;
  background: #f8f9fa;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.case-item:hover {
  background: #e6f7ff;
  border-color: #91d5ff;
}

.case-item.active {
  background: #e6f7ff;
  border-color: #409eff;
}

.case-id {
  font-weight: 600;
  color: #303133;
  font-size: 14px;
}

.case-platform {
  color: #606266;
  font-size: 12px;
  margin: 4px 0;
}

.case-amount {
  color: #409eff;
  font-size: 12px;
  font-weight: 500;
}

.va-main {
  flex: 1;
  padding: 16px;
  transition: margin-left 0.3s;
  width: 100%;
  box-sizing: border-box;
  overflow-x: hidden;
  overflow-y: visible;
  display: flex;
  flex-direction: column;
  min-height: 0;
}

.va-main.with-sidebar {
  margin-left: 300px;
  width: calc(100% - 300px);
}

.visualization-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  grid-template-rows: 1fr 1fr;
  gap: 16px;
  flex: 1;
  margin-bottom: 16px;
  width: 100%;
  box-sizing: border-box;
  min-height: 600px;
  max-height: calc(100vh - 200px);
  overflow: visible;
}

.chart-panel {
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  overflow: hidden;
  min-height: 280px;
  display: flex;
  flex-direction: column;
}

.va-status {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: white;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.status-left {
  display: flex;
  gap: 20px;
  font-size: 14px;
  color: #606266;
}

.status-right {
  display: flex;
  gap: 10px;
}

.case-detail {
  max-height: 500px;
  overflow-y: auto;
}

/* 响应式设计 */
@media (max-width: 1400px) {
  .visualization-grid {
    gap: 12px;
    height: calc(100vh - 140px);
  }
  
  .chart-panel {
    min-height: 260px;
  }
}

@media (max-width: 1200px) {
  .visualization-grid {
    grid-template-columns: 1fr;
    grid-template-rows: repeat(4, auto);
    height: auto;
    min-height: 1200px;
  }
  
  .chart-panel {
    min-height: 280px;
    height: 300px;
  }
}

@media (max-width: 768px) {
  .va-sidebar {
    width: 100%;
    top: 56px;
    height: calc(100vh - 56px);
  }
  
  .va-main.with-sidebar {
    margin-left: 0;
    width: 100%;
  }
  
  .va-header {
    padding: 10px 15px;
  }
  
  .header-left h1 {
    font-size: 20px;
  }
}
</style>

